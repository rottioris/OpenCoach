@echo off
cd /d "%~dp0"
py -3.12 -B tools\library.py
if errorlevel 1 pause
