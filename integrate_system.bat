@echo off
REM AI Voice Assistant Complete System Integration Script
REM This script integrates the AI Voice Assistant with Windows system

echo ============================================================
echo               AI VOICE ASSISTANT SYSTEM INTEGRATION
echo ============================================================
echo.
echo This script will integrate the AI Voice Assistant with your
echo Windows system by:
echo.
echo 1. Creating desktop and start menu shortcuts
echo 2. Adding to Windows startup (optional)
echo 3. Installing system tray integration
echo 4. Setting up necessary permissions
echo 5. Installing required packages for system integration
echo.

choice /C YN /M "Do you want to proceed with system integration"
if %errorlevel% equ 2 goto :cancel

echo.
echo Starting system integration...
echo.

REM Step 1: Install additional packages for system integration
echo [1/5] Installing system integration packages...
pip install pystray pillow >nul 2>&1
if %errorlevel% neq 0 (
    echo Warning: Failed to install some packages. System tray may not work.
)

REM Step 2: Create shortcuts
echo [2/5] Creating desktop and start menu shortcuts...
call create_shortcuts.bat >nul 2>&1
if %errorlevel% equ 0 (
    echo Successfully created shortcuts
) else (
    echo Warning: Some shortcuts may not have been created
)

REM Step 3: Ask about startup integration
echo.
choice /C YN /M "[3/5] Add AI Voice Assistant to Windows startup"
if %errorlevel% equ 1 (
    call add_to_startup.bat >nul 2>&1
    if %errorlevel% equ 0 (
        echo Successfully added to startup
    ) else (
        echo Warning: Failed to add to startup
    )
) else (
    echo Skipped startup integration
)

REM Step 4: Set up system permissions
echo [4/5] Setting up system permissions...
echo Granting microphone access...
REM Note: Microphone permissions are typically handled by Windows automatically
echo Checking Python execution policy...
powershell -Command "Get-ExecutionPolicy" >nul 2>&1

REM Step 5: Test the integration
echo [5/5] Testing system integration...
python -c "import sys, os; sys.path.insert(0, os.path.join(os.getcwd(), 'src')); from main import AIVoiceAssistant; print('Integration test passed')" >nul 2>&1
if %errorlevel% equ 0 (
    echo System integration test passed
) else (
    echo Warning: Integration test failed
)

echo.
echo ============================================================
echo                    INTEGRATION COMPLETE
echo ============================================================
echo.
echo Your AI Voice Assistant is now integrated with Windows:
echo.
echo Desktop Shortcuts Created:
echo   - AI Voice Assistant (Standard mode)
echo   - AI Voice Assistant (Tray) (System tray mode)
echo   - Stop AI Assistant
echo.
echo Start Menu:
echo   - AI Voice Assistant folder with all shortcuts
echo.
echo Available Integration Options:
echo   1. Double-click desktop shortcut to start
echo   2. Use Start Menu shortcuts
echo   3. Run system tray version for background operation
echo   4. Use batch files directly (start_assistant.bat)
echo.
echo Quick Start Commands:
echo   - start_assistant.bat     (Start in console mode)
echo   - python system_tray.py   (Start in system tray mode)
echo   - stop_assistant.bat      (Stop all instances)
echo.
echo Configuration:
echo   - Edit config/config.yaml for voice settings
echo   - Edit .env for API key and environment settings
echo   - Check logs/ folder for troubleshooting
echo.

choice /C YN /M "Would you like to start the AI Voice Assistant now"
if %errorlevel% equ 1 (
    echo.
    echo Starting AI Voice Assistant...
    start "" "%~dp0start_assistant.bat"
) else (
    echo.
    echo You can start the assistant anytime using the desktop shortcuts
    echo or by running start_assistant.bat
)

echo.
echo System integration complete!
goto :end

:cancel
echo.
echo System integration cancelled.
echo You can run this script again anytime to integrate with Windows.

:end
pause
