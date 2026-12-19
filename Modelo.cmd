@echo off
cd /d "%~dp0"
py -3 -B tools\local_model.py
if errorlevel 1 pause
