"""Debug: check what the ACTUAL server responds."""
import sys, os
sys.path.insert(0, r"C:\Hermes_Work\life-archive")
os.chdir(r"C:\Hermes_Work\life-archive")

# Check if there's a running uvicorn on port 8000
import subprocess
result = subprocess.run(
    "netstat -ano | findstr :8000",
    capture_output=True, text=True, shell=True
)
print("=== PORT 8000 STATUS ===")
print(result.stdout)
print(result.stderr)

# Check if there's a running process
result2 = subprocess.run(
    "tasklist | findstr python",
    capture_output=True, text=True, shell=True
)
print("=== PYTHON PROCESSES ===")
print(result2.stdout)
print(result2.stderr)

# Also check what files exist in routers
print("\n=== ROUTER FILES ===")
import os
routers_dir = "C:\\Hermes_Work\\life-archive\\app\\routers"
for f in os.listdir(routers_dir):
    fp = os.path.join(routers_dir, f)
    if os.path.isfile(fp):
        print(f"  {f}")
        # Check if it has the route
        with open(fp, 'r', encoding='utf-8') as fh:
            content = fh.read()
            if '/book' in content:
                print(f"    -> contains '/book'")
