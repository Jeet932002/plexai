@echo off
REM AI Voice Assistant System Integration Removal Script
REM This script removes the AI Voice Assistant integration from Windows

echo ========================================
echo   AI Voice Assistant - Uninstall
echo ========================================
echo.
echo This script will remove AI Voice Assistant integration:
echo - Desktop shortcuts
echo - Start Menu shortcuts  
echo - Startup integration
echo - Windows service (if installed)
echo.

choice /C YN /M "Do you want to proceed with uninstallation"
if %errorlevel% equ 2 goto :cancel

echo.
echo Removing AI Voice Assistant integration...
echo.

REM Stop any running instances
echo [1/5] Stopping AI Voice Assistant...
call stop_assistant.bat >nul 2>&1

REM Remove desktop shortcuts
echo [2/5] Removing desktop shortcuts...
del "%USERPROFILE%\Desktop\AI Voice Assistant.lnk" >nul 2>&1
del "%USERPROFILE%\Desktop\AI Voice Assistant (Tray).lnk" >nul 2>&1
del "%USERPROFILE%\Desktop\Stop AI Assistant.lnk" >nul 2>&1

REM Remove start menu shortcuts
echo [3/5] Removing Start Menu shortcuts...
rmdir /s /q "%APPDATA%\Microsoft\Windows\Start Menu\Programs\AI Voice Assistant" >nul 2>&1

REM Remove from startup
echo [4/5] Removing from Windows startup...
del "%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\AI Voice Assistant.lnk" >nul 2>&1

REM Try to remove Windows service if installed
echo [5/5] Removing Windows service (if installed)...
sc stop "AIVoiceAssistant" >nul 2>&1
sc delete "AIVoiceAssistant" >nul 2>&1

echo.
echo ========================================
echo        UNINSTALLATION COMPLETE
echo ========================================
echo.
echo AI Voice Assistant integration has been removed from:
echo - Desktop shortcuts
echo - Start Menu
echo - Windows startup
echo - Windows services
echo.
echo The application files remain in this folder.
echo You can still run the assistant manually using:
echo   start_assistant.bat
echo.
echo To completely remove the application, delete this entire folder.
echo.
goto :end

:cancel
echo.
echo Uninstallation cancelled.

:end
pause
