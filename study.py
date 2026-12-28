# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Bounded, resumable exploration of an existing local Data Seeker index.

Run the same command to resume. Hours cap a single invocation. Steps cap
the total searches for a job. Raise the steps to continue a partial run.
Keep the state file private. It contains the question and quoted evidence.
"""
from __future__ import annotations

import argparse
from collections import Counter, deque
from contextlib import contextmanager
import hashlib
from itertools import zip_longest
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import stat
import sys
import time

from briefing import ask_local, packet
import library_index as index

_APP_ID = 0x44535331
_VERSION = 1
_MAX_BYTES = 16 * 1024**2
_MAX_STEPS = 128
_PER_MINUTE = 32
_IGNORE = frozenset(('about also another answer anything been being between both could compare '
                     'data describe details different does each effects explain find first from '
                     'give have help here into like make many more most much must need only other '
                     'over please question research same should some study than their them then '
                     'these they this those through under used using very were which will would '
                     'with work your still thing really because again after before every often always').split())


def _digest(*values):
    encoded = json.dumps(values, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    return hashlib.sha256(encoded).hexdigest()


def _snapshot(db):
    """Bind to the index's stable source, committed generation and local file identity."""
    index._check_existing(db)
    before = db.stat()
    conn = index._open(db, 'ro')
    try:
        record = conn.execute('SELECT origin,generation,stats FROM snapshot').fetchone()
    finally:
        conn.close()
    after = db.stat()
    if not record or not os.path.samestat(before, after) or before.st_mtime_ns != after.st_mtime_ns:
        raise ValueError('The library changed during inspection. Use a stable, completed index.')
    return _digest(str(db), after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, record)


def _regular(path):
    meta = path.lstat()
    if not stat.S_ISREG(meta.st_mode) or meta.st_nlink != 1 or index._is_link(meta):
        raise ValueError('Use a regular, unlinked local state file only.')
    return meta


@contextmanager
def _checkpoint(path, identity, question, model):
    """Every completed unit commits separately. Only this app owns this state."""
    exists = os.path.lexists(path)
    for suffix in ('-wal', '-shm', '-journal'):
        side = Path(str(path) + suffix)
        if os.path.lexists(side):
            # A valid rollback journal may need recovery after a process crash.
            if not exists or suffix != '-journal':
                raise ValueError('Unexpected SQLite sidecar at the requested state location.')
            _regular(side)
    if exists:
        meta = _regular(path)
        with path.open('rb') as stream:
            head = stream.read(72)
        if (meta.st_size > _MAX_BYTES or head[:16] != b'SQLite format 3\0'
                or int.from_bytes(head[68:72], 'big') != _APP_ID
                or int.from_bytes(head[60:64], 'big') != _VERSION):
            raise ValueError('Choose a new state filename or an existing study checkpoint.')
    else:
        with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'wb') as f:
            created = os.fstat(f.fileno())
    conn = None
    initialized = False
    try:
        conn = sqlite3.connect(path.as_uri() + '?mode=rw', uri=True, timeout=2)
        conn.execute('PRAGMA trusted_schema=OFF')
        conn.execute('PRAGMA synchronous=FULL')
        page = conn.execute('PRAGMA page_size').fetchone()[0]
        pages = _MAX_BYTES // page
        if conn.execute(f'PRAGMA max_page_count={pages}').fetchone()[0] > pages:
            raise ValueError('State exceeds its storage ceiling.')
        conn.execute('BEGIN IMMEDIATE')
        if not exists:
            conn.execute(f'PRAGMA application_id={_APP_ID}')
            conn.execute(f'PRAGMA user_version={_VERSION}')
            conn.execute('CREATE TABLE job (identity TEXT PRIMARY KEY, question TEXT, model TEXT, '
                         'draft_for TEXT, draft TEXT)')
            conn.execute('CREATE TABLE history (step INTEGER PRIMARY KEY, event TEXT, checksum TEXT)')
            conn.execute('INSERT INTO job VALUES (?,?,?,NULL,NULL)', (identity, question, model))
        elif conn.execute('SELECT identity,question,model FROM job').fetchall() != [(identity, question, model)]:
            raise ValueError('Question, model or library snapshot changed. Choose a new state file.')
        conn.commit()
        initialized = True
        yield conn
    finally:
        if conn is not None:
            conn.close()
        if not initialized and not exists and os.path.lexists(path) and os.path.samestat(created, path.lstat()):
            path.unlink()


def _seed(question):
    """Create separate facets at clause boundaries, retaining original term order."""
    terms = index._terms(question)
    groups = []
    for clause in re.split(r'[?!,;\n]|\b(?:and|versus|vs|or)\b', question, flags=re.I):
        keys = [index._fold(t) for t in index._WORD.findall(clause)]
        useful = list(dict.fromkeys(terms[k] for k in keys if k in terms and k not in _IGNORE))
        for i in range(0, len(useful), 5):
            focus = ' '.join(useful[i:i + 5])
            if focus not in groups:
                groups.append(focus)
    if not groups or len(groups) > 16:
        raise ValueError('Use a specific question with 1–16 topic groups.')
    return groups


def _clip(hit, query):
    """Keep the matching context and correct one-based line references."""
    text = hit['text']
    target = set(index._terms(query))
    match = next((m for m in index._WORD.finditer(text) if index._fold(m[0]) in target), None)
    if match is None:
        return None
    offset = max(0, min(match.start() - 130, len(text) - 400))
    snippet = text[offset:offset + 400].rstrip()
    start = hit['start'] + text.count('\n', 0, offset)
    return dict(path=hit['path'], start=start, end=start + snippet.count('\n'), text=snippet)


def _variants(phrase):
    """Include simple English inflections during study, retaining the literal terms."""
    keys = list(index._terms(phrase))
    result = dict.fromkeys(keys)
    for key in keys:
        if not re.fullmatch(r'[a-z]{4,80}', key):
            continue
        if key.endswith('ing') and len(key) >= 6:
            root = key[:-3]
            result[root] = result[root + 'e'] = None
            if root[-1] == root[-2]:
                result[root[:-1]] = None
        elif key.endswith('ies') and len(key) > 4:
            result[key[:-3] + 'y'] = None
        elif key.endswith('s') and not key.endswith(('us', 'ss', 'is')):
            result[key[:-1]] = None
        else:
            result[key + 's'] = None
    return list(result)[:20]


def _investigate(db, task):
    focus, query, depth = task
    anchors = set(_variants(focus))
    if depth == 0:
        query = " ".join(_variants(focus))
    evidence, support, frequency = [], Counter(), Counter()
    for hit in index.search(db, query, limit=12):
        row = _clip(hit, query)
        if not row:
            continue
        words = [index._fold(w) for w in index._WORD.findall(row['text'])]
        # Every branch remains tied to at least one original topic term.
        if anchors.isdisjoint(words):
            continue
        evidence.append(row)
        terms = [w for w in words if 4 <= len(w) <= 40 and w.isalpha() and
                 w not in anchors and w not in _IGNORE and w not in index._STOP]
        support.update(set(terms))
        frequency.update(terms)
        if len(evidence) == 4:
            break
    # Prefer terms shared across passages, then frequency, then lexical order.
    # Exclude short one-off words. Only terms can become queries, never commands.
    links = []
    if depth < 2:
        ranked = sorted(support, key=lambda w: (-support[w], -frequency[w], w))
        links = [w for w in ranked if w != query and (frequency[w] > 1 or len(w) >= 6)][:2]
    return dict(task=task, evidence=evidence, links=links, at=time.time())


def _advance(queue, seen, event):
    focus, _, depth = queue.popleft()
    for word in event['links']:
        key = (focus, word.casefold())
        if key not in seen:
            queue.append([focus, word, depth + 1])
            seen.add(key)


def _synthesize(question, groups, events):
    """Interleave coverage across facets before applying the normal diversity filter."""
    by_group = {key:{} for key in groups}
    queries = {key:[] for key in groups}
    for event in events:
        focus, query, _ = event['task']
        queries[focus].append(query)
        for hit in event['evidence']:
            key = hit['path'], hit['start'], hit['end'], hit['text']
            by_group[focus].setdefault(key, hit)
    combined = {}
    for batch in zip_longest(*(group.values() for group in by_group.values())):
        for hit in batch:
            if hit is None:
                continue
            key = hit['path'], hit['start'], hit['end'], hit['text']
            if key not in combined:
                combined[key] = dict(hit, score=1 / (1 + len(combined)))
    report = packet(question, combined.values())
    report['sections'] = []
    for key in groups:
        ids = [s['id'] for s in report['sources'] if any(
            s['path'] == p and s['start'] == start and text.startswith(s['text'])
            for p, start, _, text in by_group[key])]
        report['sections'].append(dict(focus=key, queries=queries[key], source_ids=ids))
    return report


def run(question, db='library.sqlite3', state='study.sqlite3', *, hours=24, steps=24,
        model=None, allow_local_model=False, patient=False):
    """Resume an exact job. Deadlines apply between searches, not mid-operation."""
    if type(hours) not in (int, float) or not 0 < hours <= 24:
        raise ValueError('Use a positive hour limit up to 24.')
    if type(steps) is not int or not 1 <= steps <= _MAX_STEPS:
        raise ValueError('Choose 1–128 total steps.')
    if not isinstance(question, str) or not question.strip() or len(question) > 1024:
        raise ValueError('Ask a question of 1–1024 characters.')
    if (type(allow_local_model) is not bool or allow_local_model != (model is not None)
            or model is not None and (not isinstance(model, str) or not model.strip() or len(model) > 160)):
        raise ValueError('Use --model and --allow-local-model together.')
    if type(patient) is not bool:
        raise ValueError('Patient mode must be true or false.')
    deadline = time.monotonic() + hours * 3600
    total_new = 0
    while True:
        result = _batch(question, db, state, deadline, steps, model)
        total_new += result['new_steps']
        result['new_steps'] = total_new
        if not patient or result['status'] != 'rate_limit':
            return result
        # Release the SQLite reservation before sleeping. Reopen and validate
        # the complete checkpoint after each wait, keeping one overall deadline.
        before = time.monotonic()
        wait = min(result['resume_after_seconds'], deadline - before)
        if wait > 0:
            time.sleep(wait)
        now = time.monotonic()
        if now >= deadline:
            result['status'] = 'deadline'
            result['resume_after_seconds'] = max(0, math.ceil(
                result['resume_after_seconds'] - (now - before)))
            return result
        if now <= before:
            raise RuntimeError('The monotonic clock did not advance. Resume later.')


def _batch(question, db, state, deadline, steps, model):
    groups = _seed(question)
    queue = deque([[key, key, 0] for key in groups])
    seen = {(key, key.casefold()) for key in groups}
    db, state = index._database_path(db), index._database_path(state)
    if state in [Path(str(db) + suffix) for suffix in ('', '-wal', '-shm', '-journal')]:
        raise ValueError('Use a state file separate from the library.')
    snapshot = _snapshot(db)
    identity = _digest(_VERSION, question, model, snapshot)
    events, chain = [], identity
    status, retry = 'complete', 0
    with _checkpoint(state, identity, question, model) as conn:
        # Take a write reservation for each unit to prevent two workers advancing
        # the same job concurrently. The library remains read-only.
        conn.execute('BEGIN IMMEDIATE')
        for n, encoded, checksum in conn.execute('SELECT * FROM history ORDER BY step'):
            chain = _digest(chain, n, encoded)
            if n != len(events) + 1 or n > _MAX_STEPS or checksum != chain:
                raise ValueError('Damaged study history. Choose a new state file.')
            event = json.loads(encoded)
            if not queue or event['task'] != queue[0]:
                raise ValueError('Study sequence changed. Choose a new state file.')
            events.append(event)
            _advance(queue, seen, event)
        previous = len(events)
        while queue:
            if len(events) >= steps:
                status = 'step_limit'
                break
            if time.monotonic() >= deadline:
                status = 'deadline'
                break
            if len(events) >= _PER_MINUTE:
                retry = max(0, math.ceil(60 - (time.time() - events[-_PER_MINUTE]['at'])))
                if retry:
                    status = 'rate_limit'
                    break
            event = _investigate(db, queue[0])
            if _snapshot(db) != snapshot:
                raise ValueError('Library changed during study. Choose a new state file.')
            n = len(events) + 1
            encoded = json.dumps(event, ensure_ascii=False)
            chain = _digest(chain, n, encoded)
            conn.execute('INSERT INTO history VALUES (?,?,?)', (n, encoded, chain))
            conn.commit()
            events.append(event)
            _advance(queue, seen, event)
            conn.execute('BEGIN IMMEDIATE')
            if conn.execute('SELECT max(step) FROM history').fetchone()[0] != n:
                raise RuntimeError('Another study advanced this job. Resume to load its work.')
        if _snapshot(db) != snapshot:
            raise ValueError('Library changed. Choose a new state file.')
        report = _synthesize(question, groups, events)
        report.update(question=question, status=status, steps=len(events), new_steps=len(events)-previous,
                      pending=len(queue), resume_after_seconds=retry)
        if model and report['sources']:
            key, draft = conn.execute('SELECT draft_for,draft FROM job').fetchone()
            if key == chain:
                report['answer'] = draft
            elif status in ('complete', 'step_limit'):
                remaining = deadline - time.monotonic()
                if remaining > 0:
                    draft = ask_local(model, report['prompt'], timeout=min(120, remaining))
                    if len(draft) > 16384:
                        raise ValueError('Model draft exceeded 16384 characters.')
                    conn.execute('UPDATE job SET draft_for=?,draft=?', (chain, draft))
                    conn.commit()
                    report['answer'] = draft
                else:
                    report['status'] = 'deadline'
        return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('question')
    parser.add_argument('--db', default='library.sqlite3')
    parser.add_argument('--state', default='study.sqlite3')
    parser.add_argument('--hours', type=float, default=24, help='Wall time per run, at most 24 hours')
    parser.add_argument('--steps', type=int, default=24, help='Total step ceiling across restarts, 1–128')
    parser.add_argument('--patient', action='store_true',
                        help='Wait only for the local search rate limit within the same deadline.')
    parser.add_argument('--model', help='Installed local Ollama model only')
    parser.add_argument('--allow-local-model', action='store_true',
                        help='Permit sending evidence to local Ollama. Disable its cloud features first.')
    args = parser.parse_args(argv)
    report = run(**vars(args))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, RuntimeError, sqlite3.Error) as exc:
        print('Data Seeker —', exc, file=sys.stderr)
        sys.exit(1)
    except KeyboardInterrupt:
        print('Study interrupted. Re-run the same command to resume.', file=sys.stderr)
        sys.exit(130)
