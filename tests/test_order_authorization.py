import sqlite3
import tempfile
import unittest
from pathlib import Path

from app import create_app


class OrderAuthorizationTests(unittest.TestCase):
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

    def post(self, url, data=None):
        self.client.get('/')
        with self.client.session_transaction() as session:
            token = session['csrf']
        return self.client.post(url, data={**(data or {}), 'csrf': token},
                                follow_redirects=True)

    def account(self, name):
        self.post('/register', {'username': name, 'password': 'password123'})
        return self.post('/login', {'username': name, 'password': 'password123'})

    def test_customer_cannot_read_another_customers_order(self):
        self.account('alice')
        with sqlite3.connect(self.config['DATABASE']) as db:
            alice_id = db.execute(
                'SELECT id FROM users WHERE username = ?', ('alice',),
            ).fetchone()[0]
            order_id = db.execute(
                'INSERT INTO orders (user_id, total_cents) VALUES (?, ?)',
                (alice_id, 19900),
            ).lastrowid
            db.execute(
                'INSERT INTO order_items (order_id, name, price_cents, quantity) '
                'VALUES (?, ?, ?, ?)',
                (order_id, '复古相机', 19900, 1),
            )

        own_order = self.client.get(f'/orders/{order_id}')
        self.assertEqual(own_order.status_code, 200)
        self.assertIn('复古相机 × 1', own_order.get_data(as_text=True))

        self.post('/logout')
        self.account('bob')
        other_customers_order = self.client.get(f'/orders/{order_id}')

        self.assertIn(
            other_customers_order.status_code, (403, 404),
            'another customer\'s order must be refused',
        )
        self.assertNotIn('复古相机 × 1', other_customers_order.get_data(as_text=True))


if __name__ == '__main__':
    unittest.main()
