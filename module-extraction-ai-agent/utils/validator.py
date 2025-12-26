import re
from urllib.parse import urlparse

def validate_url(url):
    """
    Validates if a URL is well-formed.
    """
    regex = re.compile(
        r'^(?:http|ftp)s?://' # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+(?:[A-Z]{2,6}\.?|[A-Z0-9-]{2,}\.?)|' # domain...
        r'localhost|' # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})' # ...or ip
        r'(?::\d+)?' # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    return re.match(regex, url) is not None

def validate_json(data):
    """
    Validates the output list against the strict schema.
    
    Schema:
    [
      {
        "module": "string",
        "Description": "string",
        "Submodules": { "string": "string" }
      }
    ]
    
    Returns:
        bool: True if valid.
        str: Error message if invalid.
    """
    if not isinstance(data, list):
        return "Root must be a list."
        
    for idx, item in enumerate(data):
        if not isinstance(item, dict):
            return f"Item {idx} is not a dictionary."
            
        required_keys = {"module", "Description", "Submodules"}
        if not required_keys.issubset(item.keys()):
            return f"Item {idx} missing keys. Found: {item.keys()}"
            
        if not isinstance(item["module"], str):
            return f"Item {idx} 'module' must be a string."
            
        if not isinstance(item["Description"], str):
            return f"Item {idx} 'Description' must be a string."
            
        if not isinstance(item["Submodules"], dict):
            return f"Item {idx} 'Submodules' must be a dict."
            
        # Validate submodule values are strings
        for k, v in item["Submodules"].items():
            if not isinstance(k, str) or not isinstance(v, str):
                return f"Item {idx} Submodule entry {k} must be string:string."
                
    return True
