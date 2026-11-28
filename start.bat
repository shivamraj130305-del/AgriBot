@echo off
title AgriBot Launcher
echo ========================================================
echo       Starting AgriBot Precision Agriculture System
echo ========================================================

echo [1/2] Starting Python FastAPI Agro-DSS Backend on Port 8000...
start "AgriBot FastAPI Backend" cmd /k ".\.venv\Scripts\python.exe -m uvicorn backend.main:app --port 8000 --reload"

timeout /t 2 /nobreak >nul

echo [2/2] Starting AgriBot Web Application Server on Port 3000...
start "AgriBot Web UI" cmd /k "node server.js"

echo.
echo ========================================================
echo  All services started successfully!
echo  - Web Application : http://localhost:3000
echo  - API Docs (Swagger): http://localhost:8000/docs
echo ========================================================
pause
