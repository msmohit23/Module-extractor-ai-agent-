import argparse
import json
import sys
import os
from collections import deque

# Import local components
# Add current directory to path so imports work when running from CLI in proper context
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from crawler.fetcher import fetch_url
from crawler.link_parser import get_internal_links
from processor.cleaner import clean_html
from processor.section_parser import extract_sections
from inference.module_builder import identify_modules
from inference.submodule_mapper import map_submodules
from llm.summarizer import generate_description
from utils.logger import setup_logger
from utils.validator import validate_url, validate_json

logger = setup_logger()

def process_documentation(start_urls, max_depth=2, max_pages=50):
    """
    Orchestrates the crawling and extraction process.
    """
    all_sections = []
    visited_urls = set()
    queue = deque()
    
    # Initialize queue
    for url in start_urls:
        if validate_url(url):
            queue.append((url, 0))
            visited_urls.add(url)
        else:
            logger.error(f"Invalid Start URL: {url}")
            
    pages_crawled = 0
    
    # --- Step 1: CRAWL & PARSE ---
    while queue and pages_crawled < max_pages:
        current_url, depth = queue.popleft()
        
        logger.info(f"Crawling ({depth}/{max_depth}): {current_url}")
        html = fetch_url(current_url)
        
        if not html:
            continue
            
        pages_crawled += 1
        
        # Parse Links (Breadth-First)
        if depth < max_depth:
            new_links = get_internal_links(current_url, html, visited_urls, max_pages)
            for link in new_links:
                if link not in visited_urls:
                    visited_urls.add(link)
                    queue.append((link, depth + 1))

        # Process Content
        # 1. Clean
        soup = clean_html(html)
        if not soup:
            continue
            
        # 2. Extract Sections
        page_sections = extract_sections(soup, current_url)
        all_sections.extend(page_sections)

    logger.info(f"Crawl complete. Pages: {pages_crawled}. Total Sections: {len(all_sections)}")

    # --- Step 2: INFERENCE ---
    logger.info("Identifying modules...")
    modules_data = identify_modules(all_sections)
    
    final_output = []
    
    # --- Step 3: SUMMARIZATION & FORMATTING ---
    logger.info(f"Processing {len(modules_data)} identified modules...")
    
    for mod_name, mod_info in modules_data.items():
        # Generate description for the module
        logger.info(f"Generating summary for module: {mod_info['raw_name']}")
        description = generate_description(mod_info['content'])
        
        # Identify submodules
        submodules_raw = map_submodules(mod_info)
        
        # Summarize/Format Submodules
        # If submodule value is long content, we might want to summarize it too?
        # The requirements say "Extracts submodules... Generates descriptions for each".
        # submodule_mapper returns {name: content}. Let's summarize that content.
        
        submodules_formatted = {}
        for sub_name, sub_content in submodules_raw.items():
            # If content is short (like a list item), just use it.
            # If it's long (from H3 section), summarize it.
            if len(sub_content) > 300:
                sub_desc = generate_description(sub_content)
            else:
                 # Cleaning up list items (remove leading non-alphanum if any)
                sub_desc = sub_content
            
            submodules_formatted[sub_name] = sub_desc
            
        module_obj = {
            "module": mod_info['raw_name'],
            "Description": description,
            "Submodules": submodules_formatted
        }
        
        final_output.append(module_obj)
        
    return final_output

def main():
    parser = argparse.ArgumentParser(description="Pulse - Module Extraction AI Agent")
    parser.add_argument("--urls", nargs='+', help="List of starting URLs", required=True)
    parser.add_argument("--output", help="Output file path (default: output/output.json)", default="output/output.json")
    
    args = parser.parse_args()
    
    logger.info(f"Starting Pulse Module Extractor for: {args.urls}")
    
    # Run Orchestrator
    try:
        data = process_documentation(args.urls)
        
        # --- Step 4: VALIDATION ---
        validation_result = validate_json(data)
        if validation_result is not True:
            logger.error(f"JSON Validation warning: One or more entries might be malformed. ({validation_result})")
        else:
            logger.info("JSON Structure Validated Successfully.")

        # --- Step 5: OUTPUT ---
        logger.info(f"Extraction complete. Found {len(data)} modules.")
        
        # Print to console
        print(json.dumps(data, indent=2))
        
        # Save to file
        os.makedirs(os.path.dirname(args.output), exist_ok=True)
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
            
        logger.info(f"Output saved to {args.output}")

    except KeyboardInterrupt:
        logger.info("Process interrupted by user.")
        sys.exit(0)
    except Exception as e:
        logger.exception(f"An unexpected error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
