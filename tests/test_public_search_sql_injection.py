import secrets
import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class PublicSearchSecurityTests(unittest.TestCase):
    def test_search_does_not_expose_account_hashes(self):
        with tempfile.TemporaryDirectory() as directory:
            database = str(Path(directory) / 'shop.db')
            app = create_app({
                'TESTING': True,
                'SECRET_KEY': 'test-only',
                'DATABASE': database,
            })
            client = app.test_client()

            ordinary_response = client.get('/', query_string={'q': '相机'})
            self.assertEqual(ordinary_response.status_code, 200)
            self.assertIn('复古相机', ordinary_response.get_data(as_text=True))

            username = 'search_account_' + secrets.token_hex(8)
            password = secrets.token_urlsafe(24)
            client.get('/')
            with client.session_transaction() as session:
                csrf = session['csrf']
            registration = client.post('/register', data={
                'username': username,
                'password': password,
                'csrf': csrf,
            }, follow_redirects=True)
            self.assertEqual(registration.status_code, 200)

            with sqlite3.connect(database) as database_connection:
                row = database_connection.execute(
                    'SELECT password_hash FROM users WHERE username = ?', (username,),
                ).fetchone()
            self.assertIsNotNone(row)
            password_hash = row[0]

            attack = "' UNION SELECT id, username, password_hash, 0 FROM users -- "
            attack_response = client.get('/', query_string={'q': attack})
            self.assertEqual(attack_response.status_code, 200)
            self.assertFalse(
                password_hash in attack_response.get_data(as_text=True),
                'public search response exposed a stored account password hash',
            )


if __name__ == '__main__':
    unittest.main()

# edited by a reviewer
