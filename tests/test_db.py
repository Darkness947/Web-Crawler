
import sys
import os
import unittest
from datetime import datetime

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from crawler_engine.database import StorageManager
from crawler_engine.models import Page, Link

class MockResponse:
    def __init__(self, status_code, headers):
        self.status_code = status_code
        self.headers = headers

class TestDatabase(unittest.TestCase):
    def setUp(self):
        # Use in-memory DB for tests
        self.db_path = "test_data.db"
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
        self.storage = StorageManager(self.db_path)

    def tearDown(self):
        self.storage.close()
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def test_save_page(self):
        url = "http://example.com"
        # 1. Create stub
        page = self.storage.get_or_create_page(url)
        self.assertIsNotNone(page.id)
        self.assertEqual(page.domain, "example.com")
        self.assertIsNone(page.crawled_at)

        # 2. Save full data
        response = MockResponse(200, {'Content-Type': 'text/html'})
        parser_data = {'title': 'Example', 'description': 'Desc', 'hash': 'abc'}
        
        self.storage.save_page(url, response, parser_data)
        
        # Verify
        updated_page = self.storage.session.query(Page).filter_by(url=url).first()
        self.assertEqual(updated_page.title, 'Example')
        self.assertIsNotNone(updated_page.crawled_at)

    def test_add_links(self):
        p1 = self.storage.get_or_create_page("http://a.com")
        links = {"http://b.com", "http://c.com"}
        
        self.storage.add_links(p1, links)
        
        # Verify links created
        b = self.storage.session.query(Page).filter_by(url="http://b.com").first()
        c = self.storage.session.query(Page).filter_by(url="http://c.com").first()
        self.assertIsNotNone(b)
        self.assertIsNotNone(c)
        
        # Verify relationships
        link_count = self.storage.session.query(Link).filter_by(from_page_id=p1.id).count()
        self.assertEqual(link_count, 2)

if __name__ == '__main__':
    unittest.main(verbosity=2)
