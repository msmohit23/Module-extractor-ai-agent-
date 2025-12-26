from bs4 import BeautifulSoup, Comment
import logging

logger = logging.getLogger(__name__)

def clean_html(html_content):
    """
    Cleans HTML content by removing non-content elements.
    
    Args:
        html_content (str): Raw HTML string.
        
    Returns:
        BeautifulSoup: Cleaned BeautifulSoup object.
    """
    if not html_content:
        return None
        
    soup = BeautifulSoup(html_content, 'html.parser')

    # 1. Remove script, style, meta, link, noscript, iframe
    for tag in soup(['script', 'style', 'meta', 'link', 'noscript', 'iframe', 'svg', 'path']):
        tag.decompose()

    # 2. Remove comments
    for comment in soup.find_all(string=lambda text: isinstance(text, Comment)):
        comment.extract()

    # 3. Remove typical ignored sections (nav, footer, sidebar by tag or class)
    # This is heuristic-based and conservative
    components_to_remove = [
        'nav', 'footer', 'header', 'aside'
    ]
    for tag in components_to_remove:
        for element in soup.find_all(tag):
            element.decompose()

    # 4. Remove elements by class/id that often contain noise (optional, keep it simple for now)
    # Generic "cookie-notice", "popup", "newsletter" could be added here if needed.
    
    return soup
