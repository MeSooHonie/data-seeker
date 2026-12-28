# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Synthetic local tests. No model, network or scheduling services are used."""
import contextlib
import io
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import library_index
import study


class StudyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = self.root / 'library.sqlite3'
        self.state = self.root / 'study.sqlite3'
        self.notes = self.root / 'notes'
        self.notes.mkdir()
        self.q = 'How does routing work and what affects storage?'
        (self.notes / 'a.txt').write_text(
            'Routing selects experts. Expert latency depends on routing and caching.', encoding='utf-8')
        (self.notes / 'b.txt').write_text(
            'Storage caching reduces bandwidth demands. Storage caching helps.', encoding='utf-8')
        self.build()

    def build(self):
        library_index.build(self.notes, self.db, 2_000_000)

    def run_job(self, **kw):
        return study.run(self.q, self.db, self.state, **kw)

    def test_inflected_study_terms(self):
        keys = study._variants("weight caching")
        self.assertIn("weights", keys)
        self.assertIn("cache", keys)
        self.assertIn("caching", keys)
        self.assertIn("study", study._variants("studies"))

    def test_incremental_and_stable(self):
        first = self.run_job(steps=1)
        self.assertEqual(first['status'], 'step_limit')
        self.assertEqual(first['new_steps'], 1)
        more = self.run_job(steps=3)
        self.assertEqual(more['new_steps'], 2)
        done = self.run_job()
        self.assertEqual(done['status'], 'complete')
        self.assertEqual(done['pending'], 0)
        self.assertGreater(done['steps'], 3)
        self.assertLessEqual(done['steps'], 14)
        self.assertLessEqual(len(done['prompt']), 6000)
        self.assertLessEqual(self.state.stat().st_size, study._MAX_BYTES)
        for group in done['sections']:
            self.assertGreater(len(group['queries']), 1)
            self.assertTrue(group['source_ids'])
            self.assertEqual(len(group['queries']), len(set(group['queries'])))
        for s in done['sources']:
            self.assertIn(s['text'], (self.notes / s['path']).read_text(encoding='utf-8'))
            self.assertEqual(s['start'], 1)
            self.assertLessEqual(len(s['text']), 400)
        with patch('study.index.search', side_effect=AssertionError('repeat search')):
            again = self.run_job()
            self.assertEqual(again['new_steps'], 0)
            self.assertEqual(again['prompt'], done['prompt'])
        other = study.run(self.q, self.db, self.root / 'second.db')
        self.assertEqual(other['sections'], done['sections'])
        self.assertEqual(other['sources'], done['sources'])

    def test_interrupt_preserves_only_committed_work(self):
        original = study._investigate
        observed = []
        def interrupt(db, task):
            observed.append(task)
            if len(observed) == 2:
                raise KeyboardInterrupt
            return original(db, task)
        with patch.object(study, '_investigate', side_effect=interrupt), self.assertRaises(KeyboardInterrupt):
            self.run_job()
        resumed = self.run_job()
        self.assertEqual(resumed['new_steps'], resumed['steps'] - 1)
        self.assertEqual(resumed['sections'][1]['queries'][0], observed[-1][1])

    def test_deadline_rate_and_retry_without_sleep(self):
        with patch.object(study.time, 'monotonic', side_effect=[7, 8, 5000]):
            partial = self.run_job(hours=1)
        self.assertEqual(partial['status'], 'deadline')
        self.assertEqual(partial['steps'], 1)
        with patch.object(study, '_PER_MINUTE', 1):
            limited = self.run_job()
            self.assertEqual(limited['status'], 'rate_limit')
            self.assertGreater(limited['resume_after_seconds'], 0)
            self.assertEqual(limited['new_steps'], 0)
        self.assertEqual(self.run_job()['status'], 'complete')

    def test_patient_waits_only_for_throttle_and_resumes(self):
        clock = [3000.0]
        def wait(seconds):
            self.assertEqual(seconds, 60)
            clock[0] += seconds
        with patch.object(study, '_PER_MINUTE', 1), \
                patch.object(study.time, 'time', side_effect=lambda: clock[0]), \
                patch.object(study.time, 'monotonic', side_effect=lambda: clock[0]), \
                patch.object(study.time, 'sleep', side_effect=wait) as sleeper:
            result = self.run_job(patient=True, steps=3)
            self.assertEqual(result['status'], 'step_limit')
            self.assertEqual(result['new_steps'], 3)
            self.assertEqual(sleeper.call_count, 2)

    def test_patient_respects_overall_deadline_without_new_search(self):
        clock = [125.0]
        def wait(seconds):
            self.assertEqual(seconds, 9)
            clock[0] += seconds
        with patch.object(study, '_PER_MINUTE', 1), \
                patch.object(study.time, 'time', side_effect=lambda: clock[0]), \
                patch.object(study.time, 'monotonic', side_effect=lambda: clock[0]), \
                patch.object(study.time, 'sleep', side_effect=wait) as sleeper:
            result = self.run_job(patient=True, hours=9/3600)
            self.assertEqual(result['status'], 'deadline')
            self.assertEqual(result['new_steps'], 1)
            self.assertEqual(result['resume_after_seconds'], 51)
            sleeper.assert_called_once()

    def test_rejects_different_questions_models_and_refreshed_libraries(self):
        self.run_job(steps=1)
        with self.assertRaisesRegex(ValueError, 'snapshot'):
            study.run('Ask about routing', self.db, self.state)
        with self.assertRaisesRegex(ValueError, 'snapshot'):
            self.run_job(model='local', allow_local_model=True)
        self.build()
        with self.assertRaisesRegex(ValueError, 'snapshot'):
            self.run_job()

    def test_concurrent_rebuild_does_not_mix_findings(self):
        original = study._investigate
        def refresh(db, task):
            value = original(db, task)
            self.build()
            return value
        with patch.object(study, '_investigate', side_effect=refresh), self.assertRaisesRegex(ValueError, 'changed'):
            self.run_job()
        with contextlib.closing(sqlite3.connect(self.state)) as conn:
            self.assertEqual(conn.execute('SELECT count(*) FROM history').fetchone()[0], 0)

    def test_rejects_history_edits(self):
        self.run_job(steps=2)
        with contextlib.closing(sqlite3.connect(self.state)) as conn, conn:
            conn.execute("UPDATE history SET event='{}' WHERE step=1")
        with self.assertRaisesRegex(ValueError, 'history'):
            self.run_job()

    def test_no_clobber_and_no_links(self):
        with self.assertRaises(ValueError):
            study.run(self.q, self.db, self.db)
        with self.assertRaises(ValueError):
            study.run(self.q, self.db, Path(str(self.db) + '-journal'))
        self.state.write_text('keep', encoding='utf-8')
        with self.assertRaises(ValueError):
            self.run_job()
        self.assertEqual(self.state.read_text(encoding='utf-8'), 'keep')
        linked = self.root / 'link.db'
        try:
            linked.symlink_to(self.state)
        except (OSError, NotImplementedError):
            return
        with self.assertRaises(ValueError):
            study.run(self.q, self.db, linked)
        self.assertEqual(self.state.read_text(encoding='utf-8'), 'keep')

    def test_local_draft_only_once_after_opt_in(self):
        kwargs = dict(model='fixture', allow_local_model=True)
        with patch.object(study, 'ask_local', return_value='An example [S1].') as model:
            one = self.run_job(**kwargs)
            two = self.run_job(**kwargs)
            model.assert_called_once()
            self.assertEqual(one['answer'], two['answer'])
            self.assertEqual(model.call_args.args[1], one['prompt'])
            self.assertLessEqual(model.call_args.kwargs['timeout'], 120)
        with patch.object(study, 'ask_local', side_effect=AssertionError('No evidence')):
            empty = study.run('volcanoes', self.db, self.root / 'zero.db', **kwargs)
            self.assertNotIn('answer', empty)
            self.assertEqual(empty['steps'], 1)
            self.assertEqual(empty['sources'], [])

    def test_cli_without_model_and_input_validation(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            status = study.main([self.q, '--db', str(self.db), '--state', str(self.state),
                                 '--steps', '1', '--hours', '0.1'])
        self.assertEqual(status, 0)
        self.assertEqual(json.loads(out.getvalue())['status'], 'step_limit')
        for invalid in [{'model':'local'}, {'allow_local_model':True}, {'steps':0}, {'steps':129},
                        {'hours':0}, {'hours':25}, {'hours':float('nan')}, {'steps':True}]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.run_job(**invalid)

    def test_long_passage_keeps_correct_line_and_matching_context(self):
        text = 'Short preface.\n' + 'example ' * 90 + '\nRouting is here.\nLast line.'
        row = study._clip({'text':text, 'start':9, 'path':'doc.txt'}, 'routing')
        self.assertEqual(row['start'], 10)
        self.assertEqual(row['end'], 12)
        self.assertIn('Routing is here.', row['text'])
        self.assertIn(row['text'], text)


if __name__ == '__main__':
    unittest.main()
