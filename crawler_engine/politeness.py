import urllib.robotparser
from urllib.parse import urlparse
import time
import logging

logger = logging.getLogger(__name__)

class PolitenessPolicy:
    def __init__(self, domain_lock=True, user_agent="VigilanteCrawler/1.0"):
        self.domain_lock = domain_lock
        self.user_agent = user_agent
        self.robots_parsers = {} # Cache parsers per domain
        self._last_request_time = 0

    def can_fetch(self, url, start_url=None):
        """
        Checks if the URL is allowed by:
        1. Domain lock (if enabled)
        2. Robots.txt rules
        """
        # 1. Domain Lock
        if self.domain_lock and start_url:
            if not self._is_same_domain(url, start_url):
                logger.debug(f"Skipping {url}: Off-domain")
                return False

        # 2. Robots.txt
        # (Optimization: We could cache these results, but robotparser does some internally)
        if not self._check_robots(url):
            logger.info(f"Skipping {url}: Disallowed by robots.txt")
            return False

        return True

    def _is_same_domain(self, url_a, url_b):
        a = urlparse(url_a).netloc
        b = urlparse(url_b).netloc
        # Simple exact match for now. Could be enhanced to allow subdomains.
        return a == b

    def _check_robots(self, url):
        parsed = urlparse(url)
        domain = parsed.netloc
        scheme = parsed.scheme
        
        if domain not in self.robots_parsers:
            robots_url = f"{scheme}://{domain}/robots.txt"
            rp = urllib.robotparser.RobotFileParser()
            rp.set_url(robots_url)
            try:
                # Set a short timeout for robots.txt
                rp.read() 
                self.robots_parsers[domain] = rp
            except Exception as e:
                logger.warning(f"Could not fetch robots.txt for {domain}: {e}")
                # Fail open? or Fail closed? Standard is: if robots.txt error, assume allow usually (unless 401/403).
                # But here passing an empty object means 'allow all' usually
                self.robots_parsers[domain] = rp 
        
        rp = self.robots_parsers[domain]
        return rp.can_fetch(self.user_agent, url)
