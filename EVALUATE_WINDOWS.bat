@echo off
setlocal
cd /d "%~dp0"
echo Keep CampusDesk open before starting the evaluation.
if exist "runtime\python\python.exe" (
  "runtime\python\python.exe" benchmark.py --run-id reviewer
) else (
  py -3 benchmark.py --run-id reviewer
)
pause
