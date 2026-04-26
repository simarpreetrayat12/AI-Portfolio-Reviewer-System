#!/bin/bash

# AI Portfolio Reviewer - Startup Script for macOS/Linux

echo ""
echo "====================================================="
echo "  AI Portfolio Reviewer - Startup"
echo "====================================================="
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Error: Virtual environment not found!"
    echo "Run: python3 -m venv venv"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

echo "[1/3] Virtual environment activated"
echo ""

# Check if dependencies are installed
pip list | grep -q Django
if [ $? -ne 0 ]; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

echo "[2/3] Starting Django server..."
echo ""
echo "Django running at: http://localhost:8000"
echo "Admin panel: http://localhost:8000/admin"
echo ""
echo "Press Ctrl+C to stop Django server"
echo ""

# Start Django in background
python manage.py runserver &
DJANGO_PID=$!

sleep 3

echo "[3/3] Starting Flask AI API..."
echo ""
echo "Flask running at: http://localhost:5000"
echo "API health check: http://localhost:5000/api/health"
echo ""
echo "Both servers are running!"
echo ""
echo "====================================================="
echo "  Press Ctrl+C to stop servers"
echo "====================================================="
echo ""

# Start Flask
cd flask_ai_api
python app.py

# Cleanup
kill $DJANGO_PID
