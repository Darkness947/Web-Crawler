import time
import logging
from collections import deque
from .database import StorageManager
from .components import Fetcher, Parser
from .politeness import PolitenessPolicy

logger = logging.getLogger(__name__)

class CrawlerEngine:
    def __init__(self, start_url, max_depth=2, db_path="data.db", delay=1.0):
        self.start_url = start_url
        self.max_depth = max_depth
        self.delay = delay
        
        # Components
        self.storage = StorageManager(db_path)
        self.fetcher = Fetcher()
        self.policy = PolitenessPolicy(domain_lock=True)
        
        # In-memory frontier for this run (URL, depth)
        self.queue = deque([(start_url, 0)])
        self.visited = set()

    def run(self):
        logger.info(f"🚀 Starting crawl: {self.start_url} (Depth: {self.max_depth})")
        session = self.storage.create_session(self.start_url, self.max_depth)
        
        try:
            while self.queue:
                current_url, depth = self.queue.popleft()
                
                if depth > self.max_depth:
                    continue
                
                if current_url in self.visited:
                    continue
                
                # Check Policy
                if not self.policy.can_fetch(current_url, start_url=self.start_url):
                    self.visited.add(current_url) # Mark as visited so we don't check again
                    continue

                # Fetch
                logger.info(f"[{depth}] Fetching: {current_url}")
                response = self.fetcher.fetch(current_url)
                self.visited.add(current_url)
                time.sleep(self.delay)

                # Handle failure
                if not response or (response.status_code >= 400):
                    logger.warning(f"Failed to fetch {current_url} (Status: {getattr(response, 'status_code', 'Network Error')})")
                    self.storage.save_page(current_url, response, error="Fetch Failed")
                    continue

                # Parse
                parser = Parser(current_url, response.text)
                data = parser.parse()
                
                # Save
                page_record = self.storage.save_page(current_url, response, parser_data=data)
                self.storage.update_stats(session)
                
                # Process Links
                if depth < self.max_depth:
                    links = data['links']
                    # Save link relationships to DB
                    if page_record:
                         self.storage.add_links(page_record, links)
                    
                    # Add to queue
                    new_links_count = 0
                    for link in links:
                        # Optimization: Check visited set before queueing to reduce size
                        if link not in self.visited:
                            self.queue.append((link, depth + 1))
                            new_links_count += 1
                    logger.debug(f"Queued {new_links_count} new links")

        except KeyboardInterrupt:
            logger.info("🛑 Crawl stopped by user.")
        except Exception as e:
            logger.error(f"💥 Critical Error: {e}", exc_info=True)
        finally:
            self.storage.end_session(session)
            self.storage.close()
            logger.info("🏁 Crawl Finished.")
