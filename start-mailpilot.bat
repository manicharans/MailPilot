@echo off
cd /d "%~dp0"

netstat -ano | findstr /c:":8011 " | findstr LISTENING >nul || start "Qwen" /min cmd /k llama-server -hf bartowski/Qwen2.5-1.5B-Instruct-GGUF:Q4_K_M --port 8011
netstat -ano | findstr /c:":8000 " | findstr LISTENING >nul || start "Backend" /min /d "%~dp0backend_v2" cmd /k venv\Scripts\python.exe -m uvicorn app.main:app
netstat -ano | findstr /c:":5173 " | findstr LISTENING >nul || start "Frontend" /min /d "%~dp0frontend" cmd /k npm run dev -- --port 5173 --strictPort

if /i "%~1"=="background" exit /b

timeout /t 10 /nobreak >nul
start "" http://localhost:5173
