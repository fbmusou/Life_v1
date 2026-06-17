"""Check what version of web.py the RUNNING server is using."""
import urllib.request
import re

base = "http://127.0.0.1:8000"

# Get the /book page and check if it has our NEW search bar structure
r = urllib.request.urlopen(base + "/book", timeout=5)
html = r.read().decode('utf-8', errors='replace')

# Check for markers from our latest changes
checks = {
    "category-filter": "category-filter" in html,
    "快捷筛选": "快捷筛选" in html,
    "search-results-container": "search-results-container" in html,
    "dimension_book": "读书笔记" in html,
    "search-input": "search-input" in html,
}

print("=== Running server analysis ===")
for k, v in checks.items():
    print(f"  {k}: {'FOUND' if v else 'NOT FOUND'}")

# Check if the search bar has our NEW structure
has_new_search = "category-filter" in html and "快捷筛选" in html
print(f"\n  Server has NEW search bar structure: {has_new_search}")

# Check the search bar HTML
import re
match = re.search(r'<input[^>]*id="search-input"[^>]*>', html)
if match:
    print(f"\n  Search input attrs: {match.group()}")
