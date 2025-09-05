@echo off
REM AI Voice Assistant Stop Script
REM This script stops the AI Voice Assistant process

echo ========================================
echo   AI Voice Assistant - Stopping...
echo ========================================
echo.

REM Find and kill the assistant process
tasklist /fi "imagename eq python.exe" /fi "windowtitle eq*Voice Assistant*" >nul 2>&1
if %errorlevel% equ 0 (
    echo Stopping AI Voice Assistant process...
    taskkill /f /im python.exe /fi "windowtitle eq*Voice Assistant*" >nul 2>&1
    echo AI Voice Assistant stopped.
) else (
    echo AI Voice Assistant is not currently running.
)

REM Also try to kill by command line pattern
for /f "tokens=2" %%i in ('tasklist /fi "imagename eq python.exe" /fo csv ^| findstr "start_assistant.py"') do (
    echo Stopping AI Voice Assistant (PID: %%i)...
    taskkill /f /pid %%i >nul 2>&1
)

echo.
echo Done.
pause
