@echo off
REM Life Archive — Stop wrapper
REM Calls server_manager.py stop
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"
python server_manager.py stop
