@echo off
cd /d "%~dp0"
py -3 build_railway.py --dry-run
pause
