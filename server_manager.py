"""
Life Archive — Server Manager

Usage:
    python server_manager.py start
    python server_manager.py stop
    python server_manager.py restart
    python server_manager.py check
    python server_manager.py log

Automatically handles PID, port conflicts, and browser opening.
Safe to use from CMD, PowerShell, or Git Bash.
"""
import os
import sys
import time
import socket
import subprocess
import urllib.request
import signal

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PID_FILE = os.path.join(SCRIPT_DIR, ".life-archive.pid")
LOG_FILE = os.path.join(SCRIPT_DIR, ".life-archive.log")
HOST = "127.0.0.1"
PORT = 8000


def ensure_dirs():
    for d in ["data", "storage", "exports"]:
        os.makedirs(os.path.join(SCRIPT_DIR, d), exist_ok=True)


def get_pid():
    """Return server PID if running, else None."""
    if not os.path.exists(PID_FILE):
        return None
    try:
        pid = int(open(PID_FILE).read().strip())
    except (ValueError, IOError):
        return None
    # Check if process exists
    try:
        os.kill(pid, 0)
        return pid
    except OSError:
        return None


def is_port_in_use():
    """Check if PORT is listening on HOST."""
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1)
    try:
        s.connect((HOST, PORT))
        s.close()
        return True
    except (ConnectionRefusedError, socket.timeout, OSError):
        pass
    finally:
        try:
            s.close()
        except Exception:
            pass
    return False


def kill_process(pid):
    """Kill a process by PID (cross-platform)."""
    try:
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/F", "/PID", str(pid)],
                          capture_output=True, timeout=5)
        else:
            os.kill(pid, signal.SIGTERM)
    except Exception:
        pass


def start_server():
    ensure_dirs()

    pid = get_pid()
    if pid:
        print(f"[ERROR] Server already running (PID: {pid}).")
        print("Use 'python server_manager.py stop' or 'python server_manager.py restart'.")
        sys.exit(1)

    if is_port_in_use():
        print(f"[ERROR] Port {PORT} is already in use.")
        print("Use 'python server_manager.py stop' first or change PORT in config.")
        sys.exit(1)

    log_path = LOG_FILE
    print(f"[INFO] Starting Life Archive on http://{HOST}:{PORT} ...")
    print(f"[INFO] Log: {log_path}")

    log_fp = open(log_path, "a")
    # Windows: CREATE_NEW_PROCESS_GROUP = 0x00000200
    # This ensures the child process has its own console group
    flags = 0x00000200 if sys.platform == "win32" else 0
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app",
         "--host", HOST, "--port", str(PORT), "--log-level", "info"],
        cwd=SCRIPT_DIR,
        stdout=log_fp,
        stderr=subprocess.STDOUT,
        creationflags=flags,
    )

    # Write PID
    with open(PID_FILE, "w") as f:
        f.write(str(proc.pid))

    print(f"[INFO] Server PID: {proc.pid}")
    print("[INFO] Waiting for server to be ready...")

    # Wait for port to open (up to 45s)
    deadline = time.time() + 45
    while time.time() < deadline:
        if is_port_in_use():
            print(f"[OK] Server ready at http://{HOST}:{PORT}")
            # Open browser
            try:
                subprocess.Popen(["start", "", f"http://{HOST}:{PORT}"],
                               shell=True, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
            except Exception:
                pass
            print(f"[INFO] Browser opened at http://{HOST}:{PORT}")
            print("[INFO] Use 'python server_manager.py stop' to stop.")
            return

        time.sleep(0.5)

    print("[WARN] Server may still be starting. Check log:")
    print(f"  {log_path}")


def stop_server():
    pid = get_pid()
    if pid:
        print(f"[INFO] Stopping server (PID: {pid})...")
        kill_process(pid)
        # Wait for shutdown
        deadline = time.time() + 10
        while time.time() < deadline:
            if not is_port_in_use():
                break
            time.sleep(0.3)
        # Force kill if still alive
        if is_port_in_use():
            print("[INFO] Force killing...")
            kill_process(pid)
    else:
        print("[INFO] No server running.")

    # Clean PID file
    if os.path.exists(PID_FILE):
        os.remove(PID_FILE)
    print("[OK] Done.")


def restart_server():
    print("[INFO] Restarting...")
    stop_server()
    time.sleep(2)
    start_server()


def check_server():
    pid = get_pid()
    if pid:
        print(f"[OK] Running (PID: {pid}) at http://{HOST}:{PORT}")
        # Health check
        try:
            resp = urllib.request.urlopen(f"http://{HOST}:{PORT}/health", timeout=3)
            data = resp.read().decode()
            print(f"[OK] Health: OK")
            print(f"[INFO] {data}")
        except Exception as e:
            print(f"[WARN] Health check: {e}")
    else:
        print("[ERROR] Not running.")
        if os.path.exists(PID_FILE):
            print("[WARN] Stale PID file. Run stop first.")


def show_log():
    if not os.path.exists(LOG_FILE):
        print("[INFO] No log file yet. Start the server first.")
        return
    with open(LOG_FILE, "r", errors="replace") as f:
        lines = f.readlines()
    for line in lines[-20:]:
        print(line, end="")


def show_help():
    print("Life Archive — Server Manager")
    print()
    print("Usage:")
    print("  python server_manager.py start    Start the server")
    print("  python server_manager.py stop     Stop the server")
    print("  python server_manager.py restart  Graceful restart")
    print("  python server_manager.py check    Check status")
    print("  python server_manager.py log      Show last log lines")


if __name__ == "__main__":
    cmd = sys.argv[1].lower() if len(sys.argv) > 1 else "start"

    commands = {
        "start": start_server,
        "stop": stop_server,
        "restart": restart_server,
        "check": check_server,
        "log": show_log,
        "help": show_help,
    }

    if cmd in commands:
        commands[cmd]()
    else:
        print(f"[ERROR] Unknown command: {cmd}")
        show_help()
        sys.exit(1)
