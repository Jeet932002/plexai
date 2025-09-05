@echo off
REM AI Voice Assistant Startup Integration Script
REM This script adds the assistant to Windows startup

echo ========================================
echo   AI Voice Assistant Startup Setup
echo ========================================
echo.

REM Get current directory
set CURRENT_DIR=%~dp0

REM Get startup folder path
set STARTUP_FOLDER=%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup

echo Adding AI Voice Assistant to Windows startup...
echo Startup folder: %STARTUP_FOLDER%
echo.

REM Create shortcut to the batch file in startup folder
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%STARTUP_FOLDER%\AI Voice Assistant.lnk'); $Shortcut.TargetPath = '%CURRENT_DIR%start_assistant.bat'; $Shortcut.WorkingDirectory = '%CURRENT_DIR%'; $Shortcut.Description = 'AI Voice Assistant - Voice-controlled system assistant'; $Shortcut.Save()"

if %errorlevel% equ 0 (
    echo Successfully added AI Voice Assistant to Windows startup!
    echo The assistant will now start automatically when Windows boots.
    echo.
    echo To remove from startup, delete the shortcut from:
    echo %STARTUP_FOLDER%\AI Voice Assistant.lnk
) else (
    echo Failed to add to startup. Please try running as Administrator.
)

echo.
echo You can also manage startup programs through:
echo - Task Manager ^> Startup tab
echo - Settings ^> Apps ^> Startup
echo.
pause
