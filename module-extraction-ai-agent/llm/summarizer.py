import os
import logging
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

# Configure Gemini if key is present
API_KEY = os.getenv("GEMINI_API_KEY")
if API_KEY:
    try:
        genai.configure(api_key=API_KEY)
        logger.info("Gemini API configured successfully.")
    except Exception as e:
        logger.error(f"Failed to configure Gemini API: {e}")
        API_KEY = None
else:
    logger.warning("GEMINI_API_KEY not found. Using fallback extractive summarization.")

def get_extractive_summary(text):
    """
    Fallback: Extracts the first valid sentence.
    """
    if not text:
        return "No description available."
        
    # Split by periods/newlines to find the first sentence
    sentences = text.replace("\n", ".").split(".")
    
    for s in sentences:
        s = s.strip()
        # Heuristic: Valid sentence length and no garbage
        if len(s) > 40:
            lower_s = s.lower()
            if any(x in lower_s for x in ['click here', 'learn more', 'read more', 'sign up', 'this page']):
                continue
            return s + "."
            
    # Fallback to shorter sentence if strict check fails
    for s in sentences:
        if len(s.strip()) > 15:
             return s.strip() + "."
             
    return "Description not extracted."

def generate_description(text_content):
    """
    Generates a short description using LLM or fallback.
    
    Args:
        text_content (str): Text to summarize.
        
    Returns:
        str: One-sentence description.
    """
    if not text_content:
        return ""
        
    # Truncate input to avoid token limits (4000 chars is plenty for a summary)
    text_content = text_content[:4000]

    if not API_KEY:
        return get_extractive_summary(text_content)
        
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        prompt = (
            "Summarize the following product feature/module documentation in ONE short, factual sentence. "
            "Do not use marketing language. Do not start with 'This module...'. "
            "Just state what it allows the user to do.\n\n"
            f"Content: {text_content}"
        )
        response = model.generate_content(prompt)
        if response.text:
            return response.text.strip()
        else:
            return get_extractive_summary(text_content)
    except Exception as e:
        logger.error(f"LLM Generation failed: {e}")
        return get_extractive_summary(text_content)
