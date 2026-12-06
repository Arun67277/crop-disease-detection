@echo off
cd /d "%~dp0"
start "AgroSense Server" cmd /k python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
timeout /t 4 /nobreak > nul
start "AgroSense Public URL" cmd /k "C:\Program Files (x86)\cloudflared\cloudflared.exe" tunnel --url http://127.0.0.1:8000
