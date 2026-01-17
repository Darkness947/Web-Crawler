import requests
import hashlib
from bs4 import BeautifulSoup
from .normalization import normalize_url
import logging

logger = logging.getLogger(__name__)

class Fetcher:
    def __init__(self, user_agent="VigilanteCrawler/1.0", timeout=10):
        self.headers = {'User-Agent': user_agent}
        self.timeout = timeout

    def fetch(self, url):
        """
        Fetches the URL. Returns the requests.Response object or None if failed.
        """
        try:
            logger.debug(f"Fetching: {url}")
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status() # Raise error for 4xx/5xx
            return response
        except requests.RequestException as e:
            logger.warning(f"Fetch request failed for {url}: {e}")
            # We return None or the response object if it exists (e.g. 404 is a response)
            # But raise_for_status might hide the response body.
            # Let's adjust: Return None only for connection errors. Return response for HTTP errors?
            # Design choice: Raise exception or return None?
            # For this simple crawler, returning None for hard failures is easiest. 
            # If we want to save 404s, we need the response object.
            if isinstance(e, requests.HTTPError):
                return e.response 
            return None

class Parser:
    def __init__(self, url, html_content):
        self.url = url
        self.html = html_content
        # Use lxml if available, else html.parser
        self.soup = BeautifulSoup(html_content, 'html.parser')

    def parse(self):
        """
        Returns a dict with parsed data: title, description, links (set), hash.
        """
        return {
            'title': self._get_title(),
            'description': self._get_description(),
            'hash': self._get_hash(),
            'links': self._get_links()
        }

    def _get_title(self):
        return self.soup.title.string.strip() if self.soup.title and self.soup.title.string else "No Title"

    def _get_description(self):
        meta = self.soup.find('meta', attrs={'name': 'description'})
        content = meta['content'].strip() if meta and meta.get('content') else None
        return content

    def _get_hash(self):
        return hashlib.sha256(self.html.encode('utf-8', errors='ignore')).hexdigest()

    def _get_links(self):
        links = set()
        for anchor in self.soup.find_all('a', href=True):
            raw_href = anchor['href']
            # Cleaning logic
            clean_url = normalize_url(raw_href, base_url=self.url)
            
            # Simple validation after normalization
            if clean_url:
                links.add(clean_url)
        return links
