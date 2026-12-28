# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Small, opt-in discovery run. A single request, no arbitrary URLs or crawling."""
import http.client
import json
from pathlib import Path
import re
import urllib.parse
from briefing import parse_request
from library_index import build

HOST = "en.wikipedia.org"
UA = "DataSeeker/1.0 (https://github.com/MeSooHonie/data-seeker)"
MAX_REPLY = 2_000_000


def leads(topic, count=5):
    """Query a fixed public endpoint. Text is untrusted reference material."""
    if type(count) is not int or not 1 <= count <= 10:
        raise ValueError("Choose between 1 and 10 introductions.")
    if not isinstance(topic, str) or not 1 <= len(topic.strip()) <= 240:
        raise ValueError("Use a public topic of 1 to 240 characters.")
    query = urllib.parse.urlencode(dict(
        action="query", format="json", formatversion=2, generator="search",
        gsrsearch=topic.strip(), gsrlimit=count, gsrnamespace=0, prop="extracts",
        exintro=1, explaintext=1, exlimit=count, maxlag=5, utf8=1
    ))
    conn = http.client.HTTPSConnection(HOST, timeout=18)
    try:
        conn.request("GET", "/w/api.php?" + query,
                     headers={"User-Agent": UA, "Accept": "application/json"})
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Wikipedia returned HTTP {response.status}. No automatic retries.")
        raw = response.read(MAX_REPLY + 1)
    finally:
        conn.close()
    if len(raw) > MAX_REPLY:
        raise ValueError("Response too large. Request fewer introductions.")
    body = json.loads(raw)
    if not isinstance(body, dict) or "error" in body or not isinstance(body.get("query"), dict):
        raise ValueError("No results or a service error. Try a different public topic later.")
    pages = body["query"].get("pages")
    if not isinstance(pages, list):
        raise ValueError("No pages returned.")
    docs = {}
    for page in pages[:count]:
        if not isinstance(page, dict) or page.get("ns") != 0:
            continue
        key, title, lead = page.get("pageid"), page.get("title"), page.get("extract")
        if type(key) is not int or key <= 0 or key > 10**15:
            continue
        if not all(isinstance(s, str) and s.strip() for s in [title, lead]):
            continue
        title = re.sub(r"\s+", " ", title)[:256]
        attribution = (f"{title}\nWikipedia contributors · English Wikipedia\n"
                       f"https://en.wikipedia.org/?curid={key}\n"
                       "Plain-text introduction via TextExtracts. See article history for authors.\n"
                       "CC BY-SA 4.0 · https://creativecommons.org/licenses/by-sa/4.0/\n"
                       "Additional terms may apply. Check the source before reuse.\n\n")
        docs[f"wiki-{key}.txt"] = (attribution + lead.strip() + "\n").encode("utf-8")
    if not docs:
        raise ValueError("No article introductions found.")
    return docs


def discover(request, destination, count=5):
    """Write a new collection without overwriting any existing directory."""
    parsed = parse_request(request)
    folder = Path(destination).expanduser()
    if folder.exists() or folder.is_symlink() or not folder.parent.is_dir():
        raise ValueError("Choose a new collection name inside an existing local directory.")
    if parsed["budget_bytes"] < 131072:
        raise ValueError("Choose a larger budget for documents and index.")
    docs = leads(parsed["topic"], count)
    size = sum(map(len, docs.values()))
    available = parsed["budget_bytes"] - size
    if available < 131072:
        raise ValueError("Budget too small. No files written.")
    folder.mkdir(mode=0o700)
    source = folder / "sources"
    source.mkdir(mode=0o700)
    for name, data in docs.items():
        with (source / name).open("xb") as handle:
            handle.write(data)
    stats = build(source, folder / "library.sqlite3", available)
    return {"topic": parsed["topic"], "source": "English Wikipedia introductions",
            "requested_bytes": parsed["budget_bytes"], "saved_source_bytes": size,
            "index": stats, "db": str(folder / "library.sqlite3")}
