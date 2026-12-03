@echo off
setlocal
cd /d "%~dp0"
echo.
echo InvoicePico - local preview server
 echo The application will open at http://localhost:8000/InvoicePico/
 echo Close this window to stop the local server.
echo.
start "" "http://localhost:8000/InvoicePico/"
where py >nul 2>nul
if %ERRORLEVEL%==0 (
  py -m http.server 8000
) else (
  python -m http.server 8000
)
pause
