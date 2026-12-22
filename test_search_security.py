import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'SECRET_KEY': 'test-only',
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.app = create_app(config)
        self.client = self.app.test_client()

    def test_search_input_cannot_broaden_product_results(self):
        response = self.client.get('/', query_string={'q': "' OR 1=1 --"})

        self.assertNotIn(
            '复古相机',
            response.text,
            'SQL-shaped input must not reveal unrelated product results',
        )


if __name__ == '__main__':
    unittest.main()
