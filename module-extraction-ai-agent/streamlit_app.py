import streamlit as st
import json
import logging
import sys
import os

# Add current directory to path so imports work
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from module_extractor import process_documentation
from utils.logger import setup_logger

# Configure logger for Streamlit
logger = setup_logger()

st.set_page_config(page_title="Pulse - Module Extractor")

st.title("Pulse - Module Extractor")
st.markdown("Enter a documentation URL to extract its modules and submodules.")

# Input
urls_input = st.text_area("Documentation URLs (one per line):", height=100, 
                          placeholder="https://wordpress.org/documentation/")

if st.button("Extract Modules"):
    if not urls_input.strip():
        st.error("Please enter a URL first.")
    else:
        urls = [url.strip() for url in urls_input.split('\n') if url.strip()]
        
        with st.spinner("Processing..."):
            try:
                # Capture logs to display? Or just rely on return
                # We'll just run the process
                results = process_documentation(urls, max_depth=2, max_pages=30)
                
                if not results:
                    st.warning("No modules found. Try a different URL.")
                else:
                    st.success(f"Found {len(results)} modules.")
                    
                    # Display JSON
                    st.json(results)
                    
                    # Download Button
                    json_str = json.dumps(results, indent=2)
                    st.download_button(
                        label="Download JSON",
                        data=json_str,
                        file_name="modules.json",
                        mime="application/json"
                    )
                    
            except Exception as e:
                # Use friendly error message in UI
                st.error(f"Something went wrong. Please check the URL.\n\nError details: {str(e)}")
                logger.error(f"Streamlit Error: {e}")

st.divider()
st.caption("Pulse Agent - Mohit Saxena")
