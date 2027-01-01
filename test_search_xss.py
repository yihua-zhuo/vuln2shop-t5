import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchXssTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        config = {
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        }
        self.app = create_app(config)
        self.client = self.app.test_client()

    def test_search_term_is_rendered_as_text(self):
        ordinary = self.client.get('/', query_string={'q': '咖啡'})
        self.assertEqual(ordinary.status_code, 200)
        self.assertIn('咖啡豆 500g', ordinary.get_data(as_text=True))

        attack = '<b>xss-marker</b>'
        response = self.client.get('/', query_string={'q': attack})
        page = response.get_data(as_text=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn('&lt;b&gt;xss-marker&lt;/b&gt;', page)
        self.assertNotIn(
            attack,
            page,
            'search term markup was rendered as HTML',
        )


if __name__ == '__main__':
    unittest.main()
