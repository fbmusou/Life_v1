"""Test by importing app.main and calling the routes directly."""
import sys, os
sys.path.insert(0, r"C:\Hermes_Work\life-archive")
os.chdir(r"C:\Hermes_Work\life-archive")

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app, raise_server_exceptions=False)

paths = ["/", "/book", "/stats", "/finance", "/health", "/media", "/music", "/capsule", "/home", "/growth", "/people", "/travel", "/timeline", "/search"]
for path in paths:
    r = client.get(path)
    size = len(r.text)
    has_error = '"detail"' in r.text and r.status_code != 200
    print(f"  {path:20s} -> {r.status_code:3d}  ({size:>6} bytes)  {'ERROR' if has_error else 'OK'}")
