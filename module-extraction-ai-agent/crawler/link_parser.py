from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
import logging

logger = logging.getLogger(__name__)

# Extensions to ignore
IGNORED_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.pdf', '.zip', '.css', '.js', '.json', '.xml'}

# Path fragments to ignore (non-documentation paths)
IGNORED_PATHS = ['/login', '/signup', '/register', '/pricing', '/blog', '/careers', '/about', '/contact']

def get_internal_links(base_url, html_content, visited_urls=set(), max_pages=50):
    """
    Parses HTML to find unique internal links, respecting filters and limits.
    
    Args:
        base_url (str): The source URL.
        html_content (str): The HTML to parse.
        visited_urls (set): Set of already visited URLs.
        max_pages (int): Global limit on pages to crawl.
        
    Returns:
        set: A set of valid, unvisited internal URLs.
    """
    if len(visited_urls) >= max_pages:
        logger.info("Max page limit reached. Stopping link discovery.")
        return set()

    soup = BeautifulSoup(html_content, 'html.parser')
    links = set()
    parsed_base = urlparse(base_url)
    base_domain = parsed_base.netloc

    for a_tag in soup.find_all('a', href=True):
        href = a_tag['href']
        
        # Clean fragment identifiers
        href = href.split('#')[0]
        if not href:
            continue

        # Resolve relative URLs
        full_url = urljoin(base_url, href)
        parsed_url = urlparse(full_url)
        
        # 1. Check Domain (Internal links only)
        if parsed_url.netloc != base_domain:
            continue
            
        # 2. Check Extension
        if any(parsed_url.path.lower().endswith(ext) for ext in IGNORED_EXTENSIONS):
            continue
            
        # 3. Check Ignored Paths
        if any(ignored in parsed_url.path.lower() for ignored in IGNORED_PATHS):
            continue
            
        # 4. Exclude Visited
        if full_url not in visited_urls and full_url != base_url:
            links.add(full_url)
            
    return links
