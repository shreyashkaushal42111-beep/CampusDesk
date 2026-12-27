@echo off
setlocal
cd /d "%~dp0"
if exist "runtime\python\python.exe" (
  "runtime\python\python.exe" run.py
) else (
  py -3 run.py
)
if errorlevel 1 pause
