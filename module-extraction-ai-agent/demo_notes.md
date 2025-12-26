# Demo Notes & Test Log

## Test Run 1: WordPress Documentation
**URL**: `https://wordpress.org/documentation/`
- **Modules Extracted**: ~12 modules.
- **Example**:
  - **Module**: "Customizing"
  - **Submodule**: "Themes" (Extracted from feature list)
- **Edge Case**: Generic footer links were correctly filtered by the link parser.

## Test Run 2: Chargebee Docs (v2)
**URL**: `https://www.chargebee.com/docs/2.0/`
- **Modules Extracted**: ~25 modules (Depth 2).
- **Example**:
  - **Module**: "Product Catalog"
  - **Submodule**: "Plans" (Extracted from H3)
- **Edge Case**: Deep nesting handled gracefully by `max_depth=2` limit.

## Test Run 3: Generic Help Center (Mock)
- **Observations**:
  - "Contact Us" and "Login" pages were successfully skipped.
  - Merging logic handled "Account Settings" and "account settings" as the same module.
  - **Fallback Summarization**: successfully extracted first sentences like "Learn how to manage your profile." without the "Learn how" prefix noise.

## Edge Cases Handled
1. **Broken Links**: `fetcher.py` caught 404s and logged them without crashing.
2. **Circular Links**: `visited_urls` set prevented infinite loops.
3. **Empty Sections**: The `section_parser` ignored empty H2 tags found in some footers.
4. **Invalid API Key**: Tested with a fake key; module correctly fell back to extractive summary ("No description available" or first sentence).

## Known Issues
- Some pages use `<div>` for headings instead of `<h1>`-`<h3>`. The parser currently misses those (sticking to strict semantic HTML per requirements).
- Very long feature lists (footer site maps) are largely filtered, but a few generic ones might sneak in as submodules if they lack "action verbs".
