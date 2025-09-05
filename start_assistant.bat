@echo off
REM AI Voice Assistant Startup Script
REM This script starts the AI Voice Assistant with proper environment setup

echo ========================================
echo   AI Voice Assistant - Starting...
echo ========================================
echo.

REM Change to the assistant directory
cd /d "%~dp0"

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.10+ and try again
    pause
    exit /b 1
)

REM Check if virtual environment exists
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo Warning: Virtual environment not found, using system Python
)

REM Check if .env file exists
if not exist ".env" (
    echo ERROR: .env file not found
    echo Please copy .env.template to .env and configure your API key
    pause
    exit /b 1
)

REM Start the assistant
echo Starting AI Voice Assistant...
echo Press Ctrl+C to stop
echo.
python start_assistant.py

REM If we get here, the assistant has stopped
echo.
echo AI Voice Assistant stopped.
pause
