@echo off
REM AI Portfolio Reviewer - Startup Script for Windows

echo.
echo =====================================================
echo   AI Portfolio Reviewer - Startup
echo =====================================================
echo.

REM Check if virtual environment exists
if not exist "venv\Scripts\activate.bat" (
    echo Error: Virtual environment not found!
    echo Run: python -m venv venv
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

echo [1/3] Virtual environment activated
echo.

REM Check if dependencies are installed
pip list | find "Django" > nul
if errorlevel 1 (
    echo Installing dependencies...
    pip install -r requirements.txt
)

echo [2/3] Starting Django server...
echo.
echo Django running at: http://localhost:8000
echo Admin panel: http://localhost:8000/admin
echo.
echo Press Ctrl+C to stop Django server
echo.

REM Start Django in background
start cmd /k "python manage.py runserver"

timeout /t 3 /nobreak

echo [3/3] Starting Flask AI API...
echo.
echo Flask running at: http://localhost:5000
echo API health check: http://localhost:5000/api/health
echo.
echo Both servers are running!
echo.
echo =====================================================
echo   Press Ctrl+C in each window to stop servers
echo =====================================================
echo.

REM Start Flask
cd flask_ai_api
python app.py
