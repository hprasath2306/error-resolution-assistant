@echo off
REM ErrorResolve AI - Startup Script for Windows CMD/PowerShell

title ErrorResolve AI

echo.
echo ======================================
echo   ErrorResolve AI - Startup Script
echo ======================================
echo.

set PROJECT_DIR=%~dp0
set BACKEND_DIR=%PROJECT_DIR%backend
set FRONTEND_DIR=%PROJECT_DIR%frontend

REM Check prerequisites
echo [INFO] Checking prerequisites...

where python >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Python is not installed. Please install Python 3.10+
    pause
    exit /b 1
)

for /f "tokens=2 delims= " %%i in ('python --version 2^>^&1') do set PYTHON_VER=%%i
echo [INFO] Python version: %PYTHON_VER%

where node >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERROR] Node.js is not installed. Please install Node.js 18+
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('node --version') do set NODE_VER=%%i
echo [INFO] Node.js version: %NODE_VER%

where npm >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo [ERROR] npm is not installed. Please install npm.
    pause
    exit /b 1
)

REM Setup Backend
echo.
echo [INFO] Setting up backend...
cd /d "%BACKEND_DIR%"

if not exist "venv" (
    echo [INFO] Creating Python virtual environment...
    python -m venv venv
)

call venv\Scripts\activate.bat

echo [INFO] Installing Python dependencies...
pip install -r requirements.txt --quiet

if not exist ".env" (
    if exist ".env.example" (
        copy .env.example .env >nul
        echo.
        echo ===================================================
        echo   IMPORTANT: Edit backend\.env and add your key
        echo   GEMINI_API_KEY=your_key_here
        echo   Get free at: https://aistudio.google.com/apikey
        echo ===================================================
        echo.
    )
)

REM Setup Frontend
echo [INFO] Setting up frontend...
cd /d "%FRONTEND_DIR%"

if not exist "node_modules" (
    echo [INFO] Installing Node.js dependencies...
    call npm install --silent
)

REM Start Backend
echo.
echo [INFO] Starting backend server on http://localhost:5000...
cd /d "%BACKEND_DIR%"
call venv\Scripts\activate.bat
start "ErrorResolve-Backend" /min python app.py

timeout /t 3 /nobreak >nul

REM Start Frontend
echo [INFO] Starting frontend server on http://localhost:5173...
cd /d "%FRONTEND_DIR%"
start "ErrorResolve-Frontend" /min cmd /c "npm run dev"

timeout /t 3 /nobreak >nul

REM Open browser
echo [INFO] Opening browser...
start http://localhost:5173

echo.
echo ======================================
echo   ErrorResolve AI is running!
echo.
echo   Frontend:  http://localhost:5173
echo   Backend:   http://localhost:5000
echo.
echo   Close this window to stop services
echo ======================================
echo.

pause
REM When user presses a key, kill the background processes
taskkill /fi "WINDOWTITLE eq ErrorResolve-Backend" /f >nul 2>&1
taskkill /fi "WINDOWTITLE eq ErrorResolve-Frontend" /f >nul 2>&1
echo [INFO] All services stopped.
