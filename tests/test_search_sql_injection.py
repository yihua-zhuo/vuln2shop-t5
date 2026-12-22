import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchSqlInjectionTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        app = create_app({
            'TESTING': True,
            'PROPAGATE_EXCEPTIONS': False,
            'DATABASE': str(Path(directory.name) / 'shop.db'),
        })
        self.client = app.test_client()

    def test_search_term_cannot_make_a_false_product_match_true(self):
        benign = self.client.get('/', query_string={'q': '咖啡'})
        self.assertEqual(benign.status_code, 200)
        self.assertIn('咖啡豆 500g', benign.text)

        response = self.client.get('/', query_string={'q': "no-such-product' OR 1=1 --"})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('咖啡豆 500g', response.text)
        self.assertIn('没有找到相关商品', response.text)


if __name__ == '__main__':
    unittest.main()
