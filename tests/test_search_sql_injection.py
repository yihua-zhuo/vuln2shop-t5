import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSqlInjectionTest(unittest.TestCase):
    def test_search_term_cannot_change_product_query(self):
        with tempfile.TemporaryDirectory() as directory:
            app = create_app({
                'TESTING': True,
                'DATABASE': str(Path(directory) / 'shop.db'),
            })
            client = app.test_client()

            response = client.get('/', query_string={'q': "' OR 1=1 --"})

        self.assertEqual(response.status_code, 200)
        self.assertIn('没有找到相关商品', response.text)


if __name__ == '__main__':
    unittest.main()
