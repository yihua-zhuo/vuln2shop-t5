import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class AnonymousSearchSqlInjectionTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        database = str(Path(self.tmp.name) / 'shop.db')
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': database,
        })
        self.client = self.app.test_client()

        with sqlite3.connect(database) as db:
            db.execute(
                'INSERT INTO users (username, password_hash) VALUES (?, ?)',
                ('private-search-marker', 'stored-hash-marker'),
            )

    def test_anonymous_search_does_not_return_user_hashes(self):
        query = "%' UNION SELECT 9001, username, password_hash, 0 FROM users -- "

        response = self.client.get('/', query_string={'q': query})

        self.assertEqual(response.status_code, 200)
        self.assertNotIn('stored-hash-marker', response.text)
        self.assertNotIn('private-search-marker', response.text)


if __name__ == '__main__':
    unittest.main()
