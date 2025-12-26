import re
import logging

logger = logging.getLogger(__name__)

def normalize_heading(text):
    """
    Normalizes heading text for comparison (lowercase, remove common suffixes).
    """
    text = text.lower().strip()
    # Remove common useless words
    remove_words = ['guide', 'documentation', 'docs', 'reference', 'overview', 'introduction to']
    for word in remove_words:
        text = text.replace(word, '')
    return text.strip()

def identify_modules(sections):
    """
    Groups sections into modules based on H1/H2 headings.
    
    Args:
        sections (list): List of section dicts from section_parser.
        
    Returns:
        dict: valid_modules { "Normalized Name": { "raw_name": str, "content": str, "sections": [] } }
    """
    modules = {}
    
    # Heuristic:
    # 1. H1 is usually the page title / main module.
    # 2. H2 are often major sub-modules or distinct modules depending on page length.
    # 3. We'll treat every H1 and H2 as a "Module Candidate".
    
    for section in sections:
        level = section['level']
        heading = section['heading']
        
        if level in ['h1', 'h2']:
            norm_name = normalize_heading(heading)
            
            # Guardrail: Skip generic headings
            if norm_name in ['overview', 'introduction', 'welcome', 'summary', 'conclusion', 'getting started']:
                 continue
            
            if not norm_name:
                continue

            # Merge logic: if we already have this module, append content
            if norm_name in modules:
                modules[norm_name]['content'] += "\n" + section['content']
                modules[norm_name]['sections'].append(section)
            else:
                modules[norm_name] = {
                    "raw_name": heading,
                    "content": section['content'],
                    "sections": [section] # Keep track of constituent sections for submodule mapping
                }
        else:
            # It's an H3 or just content.
            # Assign it to the MOST RECENT extracted module.
            # If no module exists yet, create a "General" one? Or skip.
            
            if not modules:
                # No H1/H2 seen yet (unlikely in well-formed docs, but possible)
                continue
                
            # Get the last added module key
            last_key = list(modules.keys())[-1]
            modules[last_key]['content'] += "\n" + section['content']
            modules[last_key]['sections'].append(section)
            
    return modules
