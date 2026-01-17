from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from .models import Base, Page, Link, CrawlSession
from datetime import datetime
import logging
from urllib.parse import urlparse

logger = logging.getLogger(__name__)

class StorageManager:
    def __init__(self, db_path="data.db"):
        self.engine = create_engine(f'sqlite:///{db_path}')
        # Ensure tables exist
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
        self.session = self.Session()
        logger.info(f"Connected to database: {db_path}")

    def create_session(self, root_url, max_depth):
        """Starts a new crawl session implementation."""
        crawl_session = CrawlSession(root_url=root_url, max_depth=max_depth)
        self.session.add(crawl_session)
        self.session.commit()
        return crawl_session

    def end_session(self, crawl_session):
        """Marks the session as finished."""
        crawl_session.end_time = datetime.utcnow()
        self.session.commit()

    def get_or_create_page(self, url):
        """
        Retrieved a page if it exists, otherwise creates a stub.
        A stub has crawled_at=None.
        """
        page = self.session.query(Page).filter_by(url=url).first()
        if not page:
            parsed = urlparse(url)
            page = Page(url=url, domain=parsed.netloc, crawled_at=None)
            self.session.add(page)
            # Flush to get the ID, but don't strictly commit yet for speed if called in loop
            # However, for safety in this version we commit to ensure IDs are persistent
            self.session.commit()
        return page

    def save_page(self, url, response, parser_data=None, error=None):
        """
        Updates an existing page (stub) or creates a new one with full data.
        """
        try:
            page = self.get_or_create_page(url)
            
            # Update fields
            page.crawled_at = datetime.utcnow()
            
            if error:
                page.status_code = getattr(response, 'status_code', 0) if response else 0
                page.error_message = error
            elif response and parser_data:
                page.status_code = response.status_code
                page.content_type = response.headers.get('Content-Type', '')
                page.title = parser_data.get('title')
                page.description = parser_data.get('description')
                page.html_hash = parser_data.get('hash')
                page.error_message = None # Clear previous error if success

            self.session.commit()
            return page
        except Exception as e:
            logger.error(f"DB Error saving page {url}: {e}")
            self.session.rollback()
            return None

    def add_links(self, from_page, links_set):
        """
        Saves links from 'from_page' to a set of URL strings.
        Creates stubs for target URLs if they don't exist.
        """
        try:
            for link_url in links_set:
                # 1. Get/Create target page stub
                to_page = self.get_or_create_page(link_url)
                
                # 2. Check if link relationship exists
                existing_link = self.session.query(Link).filter_by(
                    from_page_id=from_page.id,
                    to_page_id=to_page.id
                ).first()
                
                if not existing_link:
                    new_link = Link(from_page_id=from_page.id, to_page_id=to_page.id)
                    self.session.add(new_link)
            
            self.session.commit()
        except Exception as e:
            logger.error(f"DB Error processing links for {from_page.url}: {e}")
            self.session.rollback()

    def update_stats(self, crawl_session):
        # Update page count for the session
        crawl_session.pages_count += 1
        self.session.commit()

    def close(self):
        self.session.close()
        self.engine.dispose()
