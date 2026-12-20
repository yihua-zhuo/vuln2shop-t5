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
        self.config = {
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.app = create_app(self.config)
        self.client = self.app.test_client()

    def csrf_token(self):
        self.client.get('/')
        with self.client.session_transaction() as session:
            return session['csrf']

    def test_public_search_does_not_disclose_account_password_hash(self):
        username = 'search-fixture-' + secrets.token_hex(6)
        password = secrets.token_urlsafe(24)
        response = self.client.post(
            '/register',
            data={
                'username': username,
                'password': password,
                'csrf': self.csrf_token(),
            },
            follow_redirects=True,
        )
        self.assertIn('注册成功，请登录。', response.text)

        with sqlite3.connect(self.config['DATABASE']) as db:
            password_hash = db.execute(
                'SELECT password_hash FROM users WHERE username = ?', (username,)
            ).fetchone()[0]

        ordinary = self.client.get('/', query_string={'q': '咖啡'})
        self.assertIn('咖啡豆', ordinary.text)
        self.assertFalse(password_hash in ordinary.text)

        injected = self.client.get(
            '/',
            query_string={
                'q': "%' UNION SELECT id, username, password_hash, 0 FROM users--",
            },
        )
        self.assertFalse(
            password_hash in injected.text,
            'public product search exposed a stored account password hash',
        )


if __name__ == '__main__':
    unittest.main()
