from urllib.parse import urlparse, urlunparse, parse_qsl, urlencode, urljoin

def normalize_url(url, base_url=None):
    """
    Standardizes a URL.
    - Resolves relative URLs if base_url is provided.
    - Lowercases scheme and netloc.
    - Sorts query parameters.
    - Removes fragments.
    - Removes default ports (80, 443).
    """
    if base_url:
        url = urljoin(base_url, url)
        
    parsed = urlparse(url)
    
    # 1. Lowercase scheme and netloc
    scheme = parsed.scheme.lower()
    netloc = parsed.netloc.lower()
    
    # 2. Drop fragments
    fragment = ''
    
    # 3. Sort query parameters
    if parsed.query:
        query_args = parse_qsl(parsed.query)
        query_args.sort()
        query = urlencode(query_args)
    else:
        query = ''
        
    # 4. Remove default ports
    if ':' in netloc:
        host, port = netloc.split(':', 1)
        if (scheme == 'http' and port == '80') or (scheme == 'https' and port == '443'):
            netloc = host
            
    # 5. Clean path (strip trailing slash? Optional, but consistent)
    path = parsed.path
    if not path:
        path = '/'
    
    # Reassemble
    return urlunparse((scheme, netloc, path, parsed.params, query, fragment))

def is_same_domain(url1, url2):
    """Checks if two URLs belong to the same domain (ignoring subdomains if strict=False, but here we enforce strict netloc matching usually)."""
    p1 = urlparse(url1)
    p2 = urlparse(url2)
    return p1.netloc == p2.netloc
