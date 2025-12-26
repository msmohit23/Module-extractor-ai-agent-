# Module Extraction AI Agent (Pulse)

**Submitted by:** Mohit Saxena  
**Email:** ms2304saxena@gmail.com  
**Institution:** SRMIST

---

## Project Overview

This is my implementation of the "Pulse" AI Agent for extracting modules from product documentation. The goal of this project was to build a tool that can crawl a documentation site, identify high-level "Modules" and "Submodules", and categorize them into a clean JSON format.

I built this using Python, primarily using `requests` for crawling and `BeautifulSoup` for parsing HTML. For the intelligent part, I used basic logic to identify headings and the Google Gemini API to generate summaries.

## Key Features

- **Crawling**: It goes to a documentation URL and finds internal links (I limited it to depth 2 and 50 pages so it doesn't run forever).
- **Module Detection**: I wrote logic to treat H1 and H2 tags as main Modules.
- **Submodule Detection**: It looks for H3 tags and list items that look like features to create Submodules.
- **Summarization**: I integrated the Gemini API to write short descriptions for each module. If the API key isn't there, I wrote a fallback function that just picks the first meaningful sentence from the text.
- **Validation**: The final JSON is checked against a strict schema to make sure it's correct.

## Project Structure

Here is how I organized my code:

- `crawler/`: Contains the code for fetching pages and finding links.
- `processor/`: Responsbile for cleaning up the HTML (removing navbars, etc.) and breaking it into sections.
- `inference/`: This is where the main logic lives for deciding what is a "Module" vs a "Submodule".
- `llm/`: My wrapper for the Google Gemini API.
- `utils/`: Helper scripts for logging and validation.
- `module_extractor.py`: The main script you run from the command line.
- `streamlit_app.py`: A simple UI I made using Streamlit to show how it works visually.

## How to Run This Project

I made it easy to run on your local machine. You just need Python installed.

### 1. Prerequisites
- Python 3.9 or newer.
- `pip` (standard python package installer).

### 2. Setup

First, download the project folder. Then, install the required libraries:

```bash
pip install -r requirements.txt
```

### 3. Running the Command Line Tool

This is the main way to use the agent. Open your terminal and run:

```bash
python module_extractor.py --urls https://wordpress.org/documentation/
```

You should see logs in the console telling you what it's crawling, and finally, it will save the result to `output/output.json`.
You can type any other URL in the place of https://wordpress.org/documentation/ to extract modules from it.

### 4. Running the Visual Demo (Streamlit)

I also built a small web interface to make it easier to test. Run this command:

```bash
python -m streamlit run streamlit_app.py
```

This will open a tab in your browser. You can paste a URL there (like the WordPress one) and click "Extract Modules" to see the results.

![App Interface](screenshots/app_screenshot.png)

*The clean, simple interface I designed.*

![Extraction Results](screenshots/results_screenshot.png)

*Example of the structured JSON output detecting modules.*

### 5. Environment Variables (Optional)

If you want to use the AI features (Gemini), you need to set your API key.
1. Rename `.env.example` to `.env`.
2. Open it and add your key: `GEMINI_API_KEY=your_key_here`.

If you don't do this, my code will just use the text extraction method, which still works fine!

## My Design Decisions

- **Why no Machine Learning?**: I stuck to a rule-based approach for identifying modules because headings (H1, H2) are usually very clear indicators of structure. It's faster and more predictable than trying to train a model for this assignment.
- **Handling Noise**: One of the biggest challenges was ignoring "junk" like "Login" links or "Contact Us" pages. I added filters in the crawler to skip those paths.
- **Summaries**: I noticed that relying only on AI can be flaky if the key is missing, so the fallback logic was important to make the tool reliable.

## Limitations

- Use on simple documentation sites. Single Page Applications (like Instagram Help) that rely 100% on JavaScript might not work well because I'm using a simple HTTP fetcher.
- It assumes the documentation is in English.

---
Thanks for reviewing my assignment!
