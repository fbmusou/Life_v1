"""Test against ACTUAL running server on port 8000."""
import urllib.request
import urllib.parse

base = "http://127.0.0.1:8000"

tests = [
    "/",
    "/book",
    "/search?q=%E9%85%B7",       # 酷
    "/search?q=%E6%97%A5",         # 日
    "/search?q=%E5%8D%9A",         # 博
    "/search?q=%E5%A3%AB",         # 士
    "/timeline",
    "/stats",
]

for path in tests:
    url = base + path
    try:
        req = urllib.request.Request(url)
        resp = urllib.request.urlopen(req, timeout=5)
        html = resp.read().decode('utf-8', errors='replace')
        status = resp.status
        preview = html[:300].replace('\n', ' ').replace('\r', '').replace('\t', '')
        has_error = '"detail"' in html or 'Not Found' in html
        print(f"\n=== {url} ===")
        print(f"  Status: {status}")
        print(f"  Has error: {has_error}")
        print(f"  Preview: {preview[:200]}...")
    except Exception as e:
        print(f"\n=== {url} ===")
        print(f"  ERROR: {e}")
