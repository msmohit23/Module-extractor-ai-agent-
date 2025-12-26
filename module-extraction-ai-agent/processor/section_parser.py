from bs4 import BeautifulSoup, NavigableString

def extract_sections(soup, source_url):
    """
    Extracts content sections grouped by headings.
    
    Args:
        soup (BeautifulSoup): Cleaned soup object.
        source_url (str): Origin URL.
        
    Returns:
        list: List of section dicts: 
              { 'heading': str, 'level': str, 'content': str, 'source_url': str }
    """
    sections = []
    
    # Heuristic: Process the body content.
    body = soup.find('body')
    if not body:
        body = soup

    current_section = {
        "heading": "Introduction", # Default top-level
        "level": "h1", # Treat as top priority
        "content_parts": [],
        "source_url": source_url
    }
    
    # Iterate through all elements in document order
    # We are interested in h1-h3 and content-bearing tags (p, ul, table).
    # To keep it simple, we won't walk the tree deeply, but look for headings in the main flow.
    # An alternative approach: find all headings, then get interactions between them.
    # But a linear scan of important tags is robust for flat docs.
    
    # Let's find all relevant tags in order
    relevant_tags = ['h1', 'h2', 'h3', 'p', 'ul', 'ol', 'table']
    all_elements = body.find_all(relevant_tags)

    for element in all_elements:
        tag_name = element.name
        
        if tag_name in ['h1', 'h2', 'h3']:
            # Heuristic: Stop accumulating content for the previous section
            # when we hit a new heading.
            
            # Save the previous section if it has content
            if current_section["content_parts"] or current_section["heading"] != "Introduction":
                # Only save if it has content OR it's a significant heading we want to keep even if empty
                # (though usually empty modules get dropped later, we keep it consistent here)
                full_content = "\n".join(current_section["content_parts"]).strip()
                
                # Filter out very short/empty sections unless they are high-level modules
                if full_content or current_section["level"] in ['h1', 'h2']:
                    sections.append({
                        "heading": current_section["heading"],
                        "level": current_section["level"],
                        "content": full_content,
                        "source_url": current_section["source_url"]
                    })
            
            # Start new section
            current_section = {
                "heading": element.get_text(strip=True),
                "level": tag_name,
                "content_parts": [],
                "source_url": source_url
            }
        
        elif tag_name in ['p', 'ul', 'ol', 'table']:
            # Add text content to current section
            text = element.get_text(separator=' ', strip=True)
            
            # Heuristic: Avoid adding massive blocks of text that might be irrelevant 
            # (e.g. if > 2000 chars in a single paragraph, might be terms of service or code dump, 
            # but for now we keep it simple as per requirements "Keep Paragraphs").
            
            if len(text) > 1: # Ignore empty nodes
                current_section["content_parts"].append(text)
                
            # SPECIAL CASE: For Module Mapper later, we might want the raw UL tag?
            # The prompt asks for "Content Extraction: Keep Lists".
            # If we just dump text, we lose list structure for "bullet-point features".
            # Improved approach: If it's a list, preserve a simplified text representation.
            if tag_name in ['ul', 'ol']:
                # Re-extract with bullets to help submodule identification
                list_items = [li.get_text(strip=True) for li in element.find_all('li')]
                # Filter meaningless items
                list_items = [li for li in list_items if len(li) > 2] 
                if list_items:
                    formatted_list = "\n".join([f"* {li}" for li in list_items])
                    # Replace the plain text part with formatted
                    # Remove the last plain part if it was added (optimization: just overwrite)
                    if current_section["content_parts"] and current_section["content_parts"][-1] == text:
                         current_section["content_parts"].pop()
                    current_section["content_parts"].append(formatted_list)

    # Append the last section
    if current_section["content_parts"]:
        full_content = "\n".join(current_section["content_parts"]).strip()
        if full_content:
             sections.append({
                "heading": current_section["heading"],
                "level": current_section["level"],
                "content": full_content,
                "source_url": current_section["source_url"]
            })
            
    return sections
