@echo off
REM Quiz Generator - Windows Start Script
REM ==================================

echo.
echo  ========================================
echo    Quiz Generator - AI Quiz Generation
echo  ========================================
echo.
echo  Starting services...
echo.

REM Check for Python
where python >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Python not found. Please install Python 3.9+ from python.org
    pause
    exit /b 1
)

REM Check for Node.js
where node >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Node.js not found. Please install Node.js from nodejs.org
    pause
    exit /b 1
)

REM Setup Backend
echo [1/4] Setting up Python virtual environment...
cd backend

if not exist "venv" (
    python -m venv venv
)

call venv\Scripts\activate.bat

echo [2/4] Installing Python dependencies...
pip install -r requirements.txt --quiet

REM Check for .env
if not exist ".env" (
    echo [WARNING] No .env file found! Creating from example...
    if exist ".env.example" (
        copy .env.example .env
    ) else (
        echo AI_API_KEY=your_gemini_api_key_here > .env
    )
    echo [IMPORTANT] Please edit backend\.env and add your Gemini API key!
    echo           Get your free key at: https://aistudio.google.com/apikey
)

echo [3/4] Starting backend server...
start /B python main.py

cd ..

REM Setup Frontend
echo [4/4] Starting frontend...
cd frontend

if not exist "node_modules" (
    echo Installing npm dependencies...
    call npm install
)

echo.
echo  ========================================
echo    Services Starting...
echo  ========================================
echo.
echo  Backend:  http://localhost:8000
echo  Frontend: http://localhost:5173
echo.
echo  Opening browser in 5 seconds...
echo  Press Ctrl+C to stop all services
echo.

timeout /t 5 /nobreak >nul
start http://localhost:5173

call npm run dev
