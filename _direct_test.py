"""Direct test against running server."""
import urllib.request
import urllib.error

base = "http://127.0.0.1:8000"

# Test with full trace
for path in ["/book", "/stats", "/finance", "/health", "/media", "/music", "/capsule", "/home", "/growth", "/people", "/travel"]:
    try:
        req = urllib.request.Request(base + path, method='GET')
        resp = urllib.request.urlopen(req, timeout=5)
        html = resp.read()
        print(f"  {path:20s} -> {resp.status} ({len(html)} bytes)")
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8', errors='replace')
        print(f"  {path:20s} -> {e.code}: {body[:200]}")
    except Exception as e:
        print(f"  {path:20s} -> ERROR: {e}")
