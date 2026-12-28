"""Exercise the sync against the throwaway Postgres database after check_migrations.py."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import psycopg

import load


class ShrinkTest(unittest.TestCase):
    def setUp(self):
        self.conn = psycopg.connect(os.environ['TEST_DATABASE_URL'])
        self.addCleanup(self.conn.close)
        self.enterContext(self.conn.transaction(force_rollback=True))
        self.folder = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.object(load, 'PUB', self.folder))

    def sync(self, dataset, rows, *, columns=None):
        Path(self.folder, 'rows.json').write_text(json.dumps(rows))
        if columns is None:
            columns = [{'name': 'title'}]
        spec = dict(id=dataset, json='/rows.json', columns=columns, title='Test', description='')
        return load.load_dataset(self.conn, spec, {}, 'test')

    def test_last_event_expires_and_next_edition_loads(self):
        self.sync('weekly-roundup', [{'title': 'Saturday market'}])
        self.conn.execute("insert into weekly_roundup (origin, record_hash) values ('manual', 'keep')")
        self.assertEqual(self.sync('weekly-roundup', [], columns=[]), (0, 1, 0, 0))
        self.assertEqual(self.conn.execute('select origin from weekly_roundup').fetchall(), [('manual',)])
        self.assertEqual(self.sync('weekly-roundup', [{'title': 'Monday meeting'}]), (1, 0, 1, 0))

    def test_empty_object_and_string_preserve_roundup(self):
        for rows in ({}, ''):
            with self.subTest(rows=rows):
                self.sync('weekly-roundup', [{'title': 'Saturday market'}])
                with self.assertRaisesRegex(load.SchemaGap, 'shrank from 1 to 0'):
                    self.sync('weekly-roundup', rows)
                self.assertEqual(self.conn.execute('select title from weekly_roundup').fetchall(), [('Saturday market',)])

    def test_empty_source_still_fails(self):
        self.sync('community-events', [{'title': 'Market'}])
        with self.assertRaisesRegex(load.SchemaGap, 'shrank from 1 to 0'):
            self.sync('community-events', [])
        self.assertEqual(self.conn.execute('select title from community_events').fetchall(), [('Market',)])

    def test_partial_drop_still_fails(self):
        rows = [{'title': str(i)} for i in range(100)]
        for dataset in ('weekly-roundup', 'community-events'):
            with self.subTest(dataset=dataset):
                self.sync(dataset, rows)
                with self.assertRaisesRegex(load.SchemaGap, 'shrank from 100 to 39'):
                    self.sync(dataset, rows[:39])
                self.assertEqual(self.sync(dataset, rows[:40]), (40, 60, 0, 0))


if __name__ == '__main__':
    unittest.main()
