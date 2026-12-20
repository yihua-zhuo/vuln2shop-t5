import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class PublicSearchPasswordHashTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.database = str(Path(self.tmp.name) / 'shop.db')
        self.app = create_app({'TESTING': True, 'DATABASE': self.database})
        self.client = self.app.test_client()

        with sqlite3.connect(self.database) as db:
            db.execute(
                'INSERT INTO users (username, password_hash) VALUES (?, ?)',
                ('search-user', 'PASSWORD_HASH_MARKER'),
            )

    def test_search_does_not_render_password_hashes(self):
        benign = self.client.get('/', query_string={'q': '相机'})
        self.assertIn('复古相机', benign.get_data(as_text=True))

        query = (
            "%' UNION SELECT 0, username, password_hash, 0 FROM users "
            "WHERE username = 'search-user' --"
        )
        response = self.client.get('/', query_string={'q': query})

        self.assertNotIn(
            'PASSWORD_HASH_MARKER', response.get_data(as_text=True),
            'public search exposed a users.password_hash value',
        )


if __name__ == '__main__':
    unittest.main()
