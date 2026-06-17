@echo off
REM Life Archive — Start wrapper
REM Calls server_manager.py with the same argument
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"
python server_manager.py %*
