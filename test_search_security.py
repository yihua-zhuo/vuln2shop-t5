import tempfile
import unittest
from pathlib import Path

from app import create_app


class ProductSearchSecurityTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.app = create_app({
            'TESTING': True,
            'DATABASE': str(Path(self.tmp.name) / 'shop.db'),
        })
        self.client = self.app.test_client()

    def test_search_does_not_treat_query_as_sql(self):
        ordinary = self.client.get('/', query_string={'q': '相机'})
        self.assertEqual(ordinary.status_code, 200)
        self.assertIn('复古相机', ordinary.text)
        self.assertNotIn('机械键盘', ordinary.text)

        attack = self.client.get('/', query_string={'q': "%' OR 1=1 -- "})
        self.assertTrue(
            '机械键盘' not in attack.text,
            'SQL injection exposed unrelated products',
        )


if __name__ == '__main__':
    unittest.main()
