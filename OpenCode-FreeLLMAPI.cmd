@echo off
cd /d "%~dp0"
py -3 -B tools\opencode_local.py
if errorlevel 1 pause
