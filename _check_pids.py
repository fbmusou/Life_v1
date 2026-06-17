"""Check what process is running on port 8000."""
import subprocess
import psutil

# Get PIDs listening on 8000
result = subprocess.run(
    "netstat -ano | findstr :8000",
    capture_output=True, text=True, shell=True
)
lines = result.stdout.strip().split('\n')
pids = set()
for line in lines:
    if 'LISTENING' in line:
        parts = line.split()
        pid = parts[-1]
        pids.add(pid)

print(f"PIDs listening on 8000: {pids}")

for pid in pids:
    try:
        proc = psutil.Process(int(pid))
        print(f"\nPID {pid}:")
        print(f"  Name: {proc.name()}")
        print(f"  CMD: {proc.cmdline()}")
        print(f"  Parent: {proc.parent().name() if proc.parent() else 'None'}")
    except Exception as e:
        print(f"\nPID {pid}: Error - {e}")
