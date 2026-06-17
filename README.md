# Life Archive - Server Manager

Personal life recording and management platform. Built with FastAPI + SQLite + HTMX + Tailwind CSS.

## Quick Start

### Install dependencies
```bash
pip install -r requirements.txt
```

### Start the server

**Option 1: Using start.bat (Windows)**
```cmd
start.bat
```

**Option 2: Using start.sh (Git Bash / Linux / macOS)**
```bash
bash start.sh
```

**Option 3: Direct Python**
```bash
python server_manager.py start
```

The server will start at http://127.0.0.1:8000 and open in your browser automatically.

### Manage the server

```bash
# Stop
start.bat stop
# or
python server_manager.py stop

# Restart
start.bat restart
# or
python server_manager.py restart

# Check status
start.bat check
# or
python server_manager.py check

# View logs
start.bat log
# or
python server_manager.py log
```

## Notes

- The server binds to 127.0.0.1 only (local access). Change HOST in .env for LAN access.
- Default port is 8000. Change PORT in .env if needed.
- Always use the stop/restart commands to shut down. Killing the terminal window may leave orphaned processes.
- Safe to run alongside Hermes Agent - different ports, no conflicts.

## Tech Stack

- Backend: Python 3.11+ / FastAPI / SQLAlchemy / Pydantic V2
- Database: SQLite (with FTS5 full-text search)
- Frontend: Jinja2 / HTMX / Tailwind CSS
- Chinese segmentation: jieba
