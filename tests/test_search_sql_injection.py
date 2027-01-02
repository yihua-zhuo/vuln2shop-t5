import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class PublicSearchSQLInjectionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.database = Path(self.tmp.name) / 'shop.db'
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': str(self.database),
        })
        self.client = self.app.test_client()

    def test_search_does_not_render_a_stored_password_hash(self):
        username = 'search_fixture_user'
        password = secrets.token_urlsafe(24)

        self.client.get('/')
        with self.client.session_transaction() as session:
            csrf = session['csrf']
        registered = self.client.post('/register', data={
            'username': username,
            'password': password,
            'csrf': csrf,
        })
        self.assertEqual(registered.status_code, 302)

        with sqlite3.connect(self.database) as db:
            row = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,),
            ).fetchone()
        self.assertIsNotNone(row)
        password_hash = row[0]

        ordinary = self.client.get('/', query_string={'q': '相机'})
        self.assertEqual(ordinary.status_code, 200)
        self.assertIn('复古相机', ordinary.get_data(as_text=True))

        attack = "' UNION SELECT id, username, password_hash, 0 FROM users -- "
        response = self.client.get('/', query_string={'q': attack})

        self.assertTrue(
            password_hash not in response.get_data(as_text=True),
            "public search exposed the seeded user's password hash",
        )


if __name__ == '__main__':
    unittest.main()

# edited by a reviewer
