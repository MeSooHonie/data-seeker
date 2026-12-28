# Data Seeker · Jordan Holmes · See LICENSE for terms.
"""Offline tests. The encyclopedia server is a mock; files and SQLite are real."""
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

import discovery
from library_index import search
from seeker import main


def page(key, title='Example', text='Fictional river tributaries.'):
    return {'pageid':key, 'title':title, 'ns':0, 'extract':text}


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.folder = Path(root.name) / 'collection'
        mock = patch('discovery.http.client.HTTPSConnection')
        self.http = mock.start()
        self.addCleanup(mock.stop)
        self.connection = self.http.return_value
        self.response = self.connection.getresponse.return_value
        self.response.status = 200
        self.set_pages(page(42))

    def set_pages(self, *rows):
        self.response.read.return_value = json.dumps({'query':{'pages':rows}}).encode()

    def test_source_attribution_and_fixed_endpoint(self):
        self.set_pages(page(2, '../../display\nname'), page(3, 'Second example'))
        docs = discovery.leads('rain & soil?source=hello', 1)
        self.assertEqual(set(docs), {'wiki-2.txt'})
        text = docs['wiki-2.txt'].decode()
        self.assertIn('Wikipedia contributors', text)
        self.assertIn('https://en.wikipedia.org/?curid=2', text)
        self.assertIn('CC BY-SA', text)
        self.assertIn('Fictional river tributaries.', text)
        self.assertNotIn('display\nname', text)
        self.assertEqual(self.http.call_args.args[0], 'en.wikipedia.org')
        method, path = self.connection.request.call_args.args
        self.assertEqual(method, 'GET')
        self.assertEqual(urlsplit(path).path, '/w/api.php')
        query = parse_qs(urlsplit(path).query)
        self.assertEqual(query['gsrsearch'], ['rain & soil?source=hello'])
        self.assertEqual(query['gsrlimit'], ['1'])
        self.assertEqual(query['explaintext'], ['1'])
        self.connection.close.assert_called_once()

    def test_real_local_collection_and_search(self):
        self.set_pages(page(20), page(33, 'Rain', 'Fictional rain patterns.'))
        result = discovery.discover('Use 2 MB to study rivers', self.folder, 2)
        self.assertEqual(result['index']['files'], 2)
        saved = self.folder / 'sources'
        self.assertEqual({f.name for f in saved.iterdir()}, {'wiki-20.txt','wiki-33.txt'})
        sizes = sum(f.stat().st_size for f in saved.iterdir())
        self.assertEqual(result['saved_source_bytes'], sizes)
        self.assertEqual(result['index']['budget_bytes'] + sizes, 2_000_000)
        self.assertLessEqual(Path(result['db']).stat().st_size + sizes, 2_000_000)
        self.assertEqual(search(result['db'], 'tributaries')[0]['path'], 'wiki-20.txt')
        if os.name == 'posix':
            for directory in (self.folder, saved):
                self.assertFalse(directory.stat().st_mode & 0o077)
        with self.assertRaises(ValueError):
            discovery.discover('Use 2 MB to study trees', self.folder)
        self.assertEqual(self.http.call_count, 1)

    def test_must_opt_in_before_network_and_no_overwrite(self):
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
            main(['discover', '1 MB for forests', '--out', str(self.folder)])
        self.assertEqual(error.exception.code, 2)
        for budget in ['0.01 MB for rivers', 'missing quota']:
            with self.assertRaises(ValueError):
                discovery.discover(budget, self.folder)
        for topic, count in [('', 2), ('a' * 241, 1), ('rain', 0), ('rain', 11), ('rain', 2.5)]:
            with self.assertRaises(ValueError):
                discovery.leads(topic, count)
        self.folder.write_text('keep', encoding='utf-8')
        with self.assertRaises(ValueError):
            discovery.discover('1 MB for rivers', self.folder)
        self.assertEqual(self.folder.read_text(encoding='utf-8'), 'keep')
        self.http.assert_not_called()

    def test_skips_wrong_namespace_missing_fields_and_bad_ids(self):
        self.set_pages(None, {}, page(-2), page(1.5), page(True), page('../../bad'),
                       page(3, text=' '), page(4, title=' '), dict(page(1), ns=1), page(12))
        self.assertEqual(set(discovery.leads('ice', 10)), {'wiki-12.txt'})

    def test_invalid_replies_and_limits_never_create_a_collection(self):
        for raw in [b'no', b'[]', b'{"query":{}}', b'{"error":"maxlag"}',
                    b'{"query":{"pages":[]}}', b'x' * (discovery.MAX_REPLY + 1)]:
            self.response.read.return_value = raw
            with self.assertRaises(ValueError):
                discovery.discover('Use 1 MB for rivers', self.folder)
            self.assertFalse(self.folder.exists())
        self.set_pages(page(1, text='X' * 5000))
        with self.assertRaises(ValueError):
            discovery.discover('Use 0.132 MB for rivers', self.folder)
        self.assertFalse(self.folder.exists())

    def test_no_follow_redirects_or_automatic_retries(self):
        for status in (301, 429, 503):
            self.response.status = status
            with self.assertRaises(RuntimeError):
                discovery.discover('Use 2 MB for tributaries', self.folder)
            self.assertFalse(self.folder.exists())
        self.assertEqual(self.http.call_count, 3)
        self.assertEqual(self.connection.close.call_count, 3)


if __name__ == '__main__':
    unittest.main()
