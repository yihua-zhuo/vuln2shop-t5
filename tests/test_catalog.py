import tempfile
import unittest
from pathlib import Path

from app import create_app


class CatalogTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        app = create_app({
            'TESTING': True,
            'DATABASE': str(Path(directory.name) / 'shop.db'),
        })
        self.client = app.test_client()

    def test_guest_can_browse_products_with_prices(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn('咖啡豆 500g', response.text)
        self.assertIn('¥24.50', response.text)
        self.assertIn('登录后选购', response.text)

    def test_search_matches_product_description(self):
        response = self.client.get('/', query_string={'q': '硬壳封面'})
        self.assertEqual(response.status_code, 200)
        self.assertIn('点阵笔记本', response.text)
        self.assertNotIn('复古相机', response.text)

# edited by a reviewer
