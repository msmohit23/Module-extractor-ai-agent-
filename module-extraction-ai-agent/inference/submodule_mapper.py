import re

def map_submodules(module_data):
    """
    Identifies submodules within a module's sections.
    
    Args:
        module_data (dict): Single module dict from module_builder.
        
    Returns:
        dict: { "Submodule Name": "Content/Description Source" }
    """
    submodules = {}
    sections = module_data.get('sections', [])
    
    # Strategy 1: Explicit Subheadings (H3)
    # If a section in this module was originally an H3, it's a direct submodule.
    
    for section in sections:
        if section['level'] == 'h3':
            sub_name = section['heading']
            content = section['content']
            if sub_name and content:
                submodules[sub_name] = content
                
    # Strategy 2: Feature Lists
    # Look for bullet points in the module's MAIN content (the H1/H2 section itself).
    # We look for lines starting with "* " that we formatted in section_parser.
    
    main_content = ""
    # Find the main H1/H2 section content
    for section in sections:
        if section['level'] in ['h1', 'h2']:
            main_content += "\n" + section['content']
            
    # Regex to find our formatted list items
    # We look for blocks of bullet points.
    lines = main_content.split('\n')
    for line in lines:
        line = line.strip()
        if line.startswith('* '):
            # This is a list item.
            # Clean it further
            item_text = line[2:].strip()
            
            # Guardrails for list items
            # 1. Length check
            if len(item_text) < 15 or len(item_text) > 300:
                continue
            
            # 2. Action verb check (Navigation garbage)
            lower_item = item_text.lower()
            if any(x in lower_item for x in ['click here', 'read more', 'learn more', 'sign up', 'login', 'register']):
                continue
                
            # Use the item text itself as the "Submodule Name" 
            # and generic description or itself as description source.
            # We treat these as "Features" which are effectively submodules.
            
            # Key = Shortened Feature Name (first 5 words)
            # Value = Full Text
            words = item_text.split()
            if len(words) > 8:
                key = " ".join(words[:5]) + "..."
            else:
                key = item_text
                
            if key not in submodules:
                # Soft Cap: Limit submodules to 10 per module to avoid overwhelming output
                if len(submodules) >= 10:
                    break
                submodules[key] = item_text

    return submodules
