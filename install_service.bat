@echo off
REM AI Voice Assistant Service Installation Script
REM Run as Administrator to install the assistant as a Windows service

echo ========================================
echo   AI Voice Assistant Service Setup
echo ========================================
echo.

REM Check if running as administrator
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: This script must be run as Administrator
    echo Right-click this file and select "Run as Administrator"
    pause
    exit /b 1
)

echo Installing AI Voice Assistant as Windows Service...
echo.

REM Get current directory
set CURRENT_DIR=%~dp0

REM Create service using SC command
sc create "AIVoiceAssistant" binPath= "\"%CURRENT_DIR%service_wrapper.exe\"" DisplayName= "AI Voice Assistant" start= auto description= "AI-powered voice assistant for Windows system control"

if %errorlevel% equ 0 (
    echo Service installed successfully!
    echo.
    echo Starting the service...
    sc start "AIVoiceAssistant"
    
    if %errorlevel% equ 0 (
        echo Service started successfully!
        echo The AI Voice Assistant will now start automatically with Windows.
    ) else (
        echo Service installed but failed to start. You can start it manually from Services.msc
    )
) else (
    echo Failed to install service. Please check if you're running as Administrator.
)

echo.
echo You can manage the service using:
echo - Services.msc (Windows Services Manager)
echo - sc start AIVoiceAssistant (to start)
echo - sc stop AIVoiceAssistant (to stop)
echo - sc delete AIVoiceAssistant (to uninstall)
echo.
pause
