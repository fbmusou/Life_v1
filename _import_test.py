"""Check if web.py module loads without errors."""
import sys, os
sys.path.insert(0, r"C:\Hermes_Work\life-archive")
os.chdir(r"C:\Hermes_Work\life-archive")

try:
    from app.routers import web
    print("web.py imported successfully")
    print(f"Router has {len(web.router.routes)} routes")
    for r in web.router.routes:
        print(f"  {r.path}")
except Exception as e:
    import traceback
    print(f"Import failed: {e}")
    traceback.print_exc()
