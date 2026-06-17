#!/bin/bash
# ═══════════════════════════════════════════════════════════
#  Life Archive — Startup Script (Bash/Git Bash)
#
#  Usage:
#    bash start.sh              # Start server normally
#    bash start.sh --foreground # Stay in foreground (no backgrounding)
#    bash stop.sh               # Kill running server
#    bash check.sh              # Check if server is running
#    bash restart.sh            # Graceful restart
# ═══════════════════════════════════════════════════════════

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

PID_FILE="$SCRIPT_DIR/.life-archive.pid"
LOG_FILE="$SCRIPT_DIR/.life-archive.log"
HOST="127.0.0.1"
PORT="8000"

# ── Helpers ──────────────────────────────────────────────────

print_ok()    { echo -e "\033[32m✓\033[0m  $*"; }
print_warn()  { echo -e "\033[33m⚠\033[0m  $*"; }
print_error() { echo -e "\033[31m✗\033[0m  $*"; }
print_info()  { echo -e "\033[36mℹ\033[0m  $*"; }

check_port() {
    # Returns 0 if port is free, 1 if occupied
    if command -v netstat > /dev/null 2>&1; then
        netstat -ano 2>/dev/null | grep -q ":${PORT}.*LISTENING"
        return $?
    elif command -v lsof > /dev/null 2>&1; then
        lsof -i :${PORT} > /dev/null 2>&1
        return $?
    elif command -v ss > /dev/null 2>&1; then
        ss -tlnp 2>/dev/null | grep -q ":${PORT} "
        return $?
    fi
    # Fallback: try connecting
    (echo > /dev/tcp/localhost/${PORT}) 2>/dev/null
    return $?
}

get_port_pid() {
    if command -v netstat > /dev/null 2>&1; then
        netstat -ano 2>/dev/null | grep ":${PORT}.*LISTENING" | awk '{print $NF}' | tail -1
    elif command -v lsof > /dev/null 2>&1; then
        lsof -ti:${PORT} 2>/dev/null | head -1
    fi
}

is_server_running() {
    if [ -f "$PID_FILE" ]; then
        local pid
        pid=$(cat "$PID_FILE")
        if kill -0 "$pid" 2>/dev/null; then
            return 0
        else
            # Stale PID file
            rm -f "$PID_FILE"
            return 1
        fi
    fi
    return 1
}

kill_server() {
    if [ -f "$PID_FILE" ]; then
        local pid
        pid=$(cat "$PID_FILE")
        if kill -0 "$pid" 2>/dev/null; then
            print_info "Shutting down server (PID: $pid)..."
            kill "$pid" 2>/dev/null || true
            # Wait up to 5 seconds for graceful shutdown
            local count=0
            while kill -0 "$pid" 2>/dev/null && [ $count -lt 50 ]; do
                sleep 0.1
                count=$((count + 1))
            done
            # Force kill if still alive
            if kill -0 "$pid" 2>/dev/null; then
                print_info "Force killing (PID: $pid)..."
                kill -9 "$pid" 2>/dev/null || true
            fi
            print_ok "Server stopped."
        fi
        rm -f "$PID_FILE"
    fi
}

# ── Commands ─────────────────────────────────────────────────

cmd_start() {
    # Check if already running
    if is_server_running; then
        local pid
        pid=$(cat "$PID_FILE")
        print_error "Server is already running (PID: $pid)."
        print_info "Use 'bash restart.sh' to restart or 'bash stop.sh' to stop first."
        return 1
    fi

    # Check port
    if check_port; then
        local existing_pid
        existing_pid=$(get_port_pid)
        print_error "Port $PORT is already in use by PID $existing_pid."
        print_info "Use 'bash stop.sh' to stop, or change PORT in config."
        return 1
    fi

    # Ensure required dirs exist
    mkdir -p data storage exports

    print_info "Starting Life Archive on http://${HOST}:${PORT} ..."

    # Launch uvicorn in background
    python -m uvicorn app.main:app \
        --host "$HOST" \
        --port "$PORT" \
        --log-level info \
        > "$LOG_FILE" 2>&1 \
        &

    local pid=$!
    echo "$pid" > "$PID_FILE"

    print_info "Server starting (PID: $pid)..."
    print_info "Log file: $LOG_FILE"
    print_info "Press Ctrl+C to stop, or use 'bash stop.sh'"

    # Wait for server to be ready (up to 15 seconds)
    local count=0
    local ready=false
    while [ $count -lt 150 ]; do
        if check_port; then
            # Port is now listening
            # Give it one more moment to fully initialize
            sleep 0.5
            ready=true
            break
        fi
        sleep 0.1
        count=$((count + 1))
    done

    if $ready; then
        print_ok "Server is ready at http://${HOST}:${PORT}"
        print_info "Open in browser: http://${HOST}:${PORT}"
    else
        print_warn "Server may still be starting. Check log: $LOG_FILE"
        print_info "Port status will be checked again when you run 'bash check.sh'"
    fi
}

cmd_stop() {
    if is_server_running; then
        kill_server
    else
        print_info "No server running."
        rm -f "$PID_FILE"
    fi
}

cmd_restart() {
    print_info "Restarting Life Archive..."
    cmd_stop
    sleep 1
    cmd_start
}

cmd_check() {
    if is_server_running; then
        local pid
        pid=$(cat "$PID_FILE")
        print_ok "Server is running (PID: $pid) at http://${HOST}:${PORT}"
        
        # Verify HTTP response
        if command -v curl > /dev/null 2>&1; then
            local health
            health=$(curl -s -o /dev/null -w "%{http_code}" "http://${HOST}:${PORT}/health" 2>/dev/null || echo "000")
            if [ "$health" = "200" ]; then
                print_ok "Health check: OK (HTTP $health)"
                local body
                body=$(curl -s "http://${HOST}:${PORT}/health" 2>/dev/null)
                print_info "Response: $body"
            else
                print_warn "Health check: HTTP $health (server may be starting)"
            fi
        fi
    else
        print_error "Server is NOT running."
        if [ -f "$PID_FILE" ]; then
            local stale_pid
            stale_pid=$(cat "$PID_FILE")
            print_warn "Stale PID file found ($stale_pid). Run 'bash stop.sh' to clean up."
        fi
    fi
}

cmd_log() {
    if [ -f "$LOG_FILE" ]; then
        tail -20 "$LOG_FILE"
    else
        print_info "No log file yet. Start the server first."
    fi
}

cmd_tail() {
    if [ -f "$LOG_FILE" ]; then
        print_info "Tailing log (Ctrl+C to stop)..."
        tail -f "$LOG_FILE"
    else
        print_info "No log file yet. Start the server first."
    fi
}

# ── Main ─────────────────────────────────────────────────────

case "${1:-start}" in
    start|"")
        cmd_start
        ;;
    stop)
        cmd_stop
        ;;
    restart)
        cmd_restart
        ;;
    check)
        cmd_check
        ;;
    log)
        cmd_log
        ;;
    tail)
        cmd_tail
        ;;
    *)
        echo "Life Archive — Server Management"
        echo ""
        echo "Usage: bash $0 <command>"
        echo ""
        echo "Commands:"
        echo "  start   Start the server (default)"
        echo "  stop    Stop the running server"
        echo "  restart Graceful restart"
        echo "  check   Check server status and health"
        echo "  log     Show last 20 lines of log"
        echo "  tail    Follow log in real time"
        ;;
esac
