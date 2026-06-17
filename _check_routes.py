"""Check what routes FastAPI actually registered."""
import sys, os
sys.path.insert(0, r"C:\Hermes_Work\life-archive")
os.chdir(r"C:\Hermes_Work\life-archive")

from app.main import app

print("=== All registered routes ===")
for route in app.routes:
    methods = getattr(route, 'methods', None)
    path = getattr(route, 'path', None)
    if path:
        print(f"  {str(methods or 'GET'):12s} {path}")
