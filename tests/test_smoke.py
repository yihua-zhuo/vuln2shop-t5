import tempfile
import unittest
from pathlib import Path

import receipts
from app import create_app


class RepositorySmokeTests(unittest.TestCase):
    def test_receipt_round_trip(self):
        payload = {'order_id': 7, 'total_cents': 2450}
        signed = receipts.sign_receipt(payload)

        self.assertEqual(signed['receipt'], payload)
        self.assertTrue(receipts.verify_receipt(signed))

    def test_app_constructs_and_lists_products(self):
        with tempfile.TemporaryDirectory() as directory:
            app = create_app({
                'TESTING': True,
                'SECRET_KEY': 'test-secret',
                'DATABASE': str(Path(directory) / 'shop.db'),
            })
            response = app.test_client().get('/')

        self.assertEqual(response.status_code, 200)
        self.assertIn('复古相机', response.get_data(as_text=True))
