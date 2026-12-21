import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class PublicSearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.database = str(Path(self.tmp.name) / 'shop.db')
        self.app = create_app({
            'TESTING': True,
            'SECRET_KEY': secrets.token_hex(32),
            'DATABASE': self.database,
        })
        self.client = self.app.test_client()

    def post(self, url, data):
        self.client.get('/')
        with self.client.session_transaction() as session:
            token = session['csrf']
        return self.client.post(url, data={**data, 'csrf': token}, follow_redirects=True)

    def test_public_search_does_not_expose_customer_password_hash(self):
        username = 'search-fixture-' + secrets.token_hex(8)
        password = secrets.token_urlsafe(24)
        self.post('/register', {'username': username, 'password': password})

        with sqlite3.connect(self.database) as db:
            row = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,)
            ).fetchone()
        self.assertIsNotNone(row)
        password_hash = row[0]

        query = "%' UNION SELECT id, username, password_hash, 0 FROM users -- "
        response = self.client.get('/', query_string={'q': query})

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            password_hash not in response.get_data(as_text=True),
            'public search exposed a customer password hash',
        )


if __name__ == '__main__':
    unittest.main()
