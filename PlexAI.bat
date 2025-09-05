@echo off
cd /d "%~dp0"
echo =====================================
echo   PlexAI - Multilingual Voice Assistant
echo   Complete voice control with Plex media
echo =====================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    echo.
    pause
    exit /b 1
)

REM Check if config exists
if not exist "config\config.yaml" (
    echo ERROR: Configuration file not found: config\config.yaml
    echo Please ensure PlexAI is properly configured
    echo.
    pause
    exit /b 1
)

REM Check if main application exists
if not exist "src\plexai_main.py" (
    echo ERROR: PlexAI application not found: src\plexai_main.py
    echo.
    pause
    exit /b 1
)

echo Starting PlexAI...
echo.
echo Available commands:
echo - "Plex" (English) 
echo - "प्लेक्स" (Hindi)
echo - "প্লেক্স" (Bengali)
echo.
echo Plex Commands:
echo - "Open Plex" or "plex kholo"
echo - "Play", "Pause", "Next", "Previous"
echo - "Search movies", "Close plex"
echo.

REM Start PlexAI
python src\plexai_main.py

REM Handle exit
if %errorlevel% neq 0 (
    echo.
    echo PlexAI exited with error code %errorlevel%
    echo.
)

pause
