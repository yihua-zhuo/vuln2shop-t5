import tempfile
import unittest
from pathlib import Path

from app import create_app


class SearchXssTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        app = create_app({
            'TESTING': True,
            'DATABASE': str(Path(directory.name) / 'shop.db'),
        })
        self.client = app.test_client()

    def test_search_term_is_escaped(self):
        ordinary = self.client.get('/', query_string={'q': '相机'})
        self.assertEqual(ordinary.status_code, 200)
        self.assertIn('复古相机', ordinary.text)

        marker = '<b>search-marker</b>'
        response = self.client.get('/', query_string={'q': marker})
        self.assertEqual(response.status_code, 200)
        self.assertNotIn(marker, response.text)
        self.assertIn('&lt;b&gt;search-marker&lt;/b&gt;', response.text)


if __name__ == '__main__':
    unittest.main()
