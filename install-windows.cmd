@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  python -I -B "%~dp0install.py" %*
) else (
  py -3 -I -B "%~dp0install.py" %*
)
if errorlevel 1 (
  echo Setup stopped. See index.html. Install Python 3.11+ with Tk from python.org.
  if "%~1"=="" pause
  exit /b 1
)
exit /b 0
