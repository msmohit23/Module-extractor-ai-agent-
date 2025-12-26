import requests
import logging

# Configure logging for this module
logger = logging.getLogger(__name__)

def fetch_url(url):
    """
    Fetches the content of a URL with a polite User-Agent.
    
    Args:
        url (str): The URL to fetch.
        
    Returns:
        str: The HTML content if successful, None otherwise.
    """
    headers = {
        'User-Agent': 'Pulse-Module-Extractor/1.0 (Student Assignment; +http://localhost)'
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10, allow_redirects=True)
        
        # Check if we were redirected to a different domain (optional check, but good for logs)
        if response.history:
            logger.info(f"Redirected from {url} to {response.url}")
            
        # Check Content-Type
        content_type = response.headers.get('Content-Type', '').lower()
        if 'text/html' not in content_type:
            logger.warning(f"Skipping {url}: Non-HTML content type ({content_type})")
            return None
            
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        logger.error(f"Failed to fetch {url}: {e}")
        return None
