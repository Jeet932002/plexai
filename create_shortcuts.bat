@echo off
REM AI Voice Assistant Desktop Shortcuts Creation Script
REM Creates convenient shortcuts on desktop and start menu

echo ========================================
echo   AI Voice Assistant Shortcuts Setup
echo ========================================
echo.

REM Get current directory
set CURRENT_DIR=%~dp0

REM Get desktop path
set DESKTOP=%USERPROFILE%\Desktop

REM Get start menu path
set START_MENU=%APPDATA%\Microsoft\Windows\Start Menu\Programs

echo Creating desktop shortcuts...
echo.

REM Create desktop shortcut for starting the assistant
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%DESKTOP%\AI Voice Assistant.lnk'); $Shortcut.TargetPath = '%CURRENT_DIR%start_assistant.bat'; $Shortcut.WorkingDirectory = '%CURRENT_DIR%'; $Shortcut.Description = 'AI Voice Assistant - Voice-controlled system assistant'; $Shortcut.IconLocation = 'shell32.dll,23'; $Shortcut.Save()"

REM Create desktop shortcut for system tray version
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%DESKTOP%\AI Voice Assistant (Tray).lnk'); $Shortcut.TargetPath = 'python'; $Shortcut.Arguments = '%CURRENT_DIR%system_tray.py'; $Shortcut.WorkingDirectory = '%CURRENT_DIR%'; $Shortcut.Description = 'AI Voice Assistant - System Tray Mode'; $Shortcut.IconLocation = 'shell32.dll,23'; $Shortcut.Save()"

REM Create desktop shortcut for stopping the assistant
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%DESKTOP%\Stop AI Assistant.lnk'); $Shortcut.TargetPath = '%CURRENT_DIR%stop_assistant.bat'; $Shortcut.WorkingDirectory = '%CURRENT_DIR%'; $Shortcut.Description = 'Stop AI Voice Assistant'; $Shortcut.IconLocation = 'shell32.dll,27'; $Shortcut.Save()"

echo Creating Start Menu shortcuts...
echo.

REM Create start menu folder
if not exist "%START_MENU%\AI Voice Assistant" mkdir "%START_MENU%\AI Voice Assistant"

REM Create start menu shortcut for starting the assistant
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%START_MENU%\AI Voice Assistant\AI Voice Assistant.lnk'); $Shortcut.TargetPath = '%CURRENT_DIR%start_assistant.bat'; $Shortcut.WorkingDirectory = '%CURRENT_DIR%'; $Shortcut.Description = 'AI Voice Assistant - Voice-controlled system assistant'; $Shortcut.IconLocation = 'shell32.dll,23'; $Shortcut.Save()"

REM Create start menu shortcut for system tray version
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%START_MENU%\AI Voice Assistant\AI Voice Assistant (System Tray).lnk'); $Shortcut.TargetPath = 'python'; $Shortcut.Arguments = '%CURRENT_DIR%system_tray.py'; $Shortcut.WorkingDirectory = '%CURRENT_DIR%'; $Shortcut.Description = 'AI Voice Assistant - System Tray Mode'; $Shortcut.IconLocation = 'shell32.dll,23'; $Shortcut.Save()"

REM Create start menu shortcut for stopping
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%START_MENU%\AI Voice Assistant\Stop AI Assistant.lnk'); $Shortcut.TargetPath = '%CURRENT_DIR%stop_assistant.bat'; $Shortcut.WorkingDirectory = '%CURRENT_DIR%'; $Shortcut.Description = 'Stop AI Voice Assistant'; $Shortcut.IconLocation = 'shell32.dll,27'; $Shortcut.Save()"

REM Create start menu shortcut for settings
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%START_MENU%\AI Voice Assistant\Settings.lnk'); $Shortcut.TargetPath = '%CURRENT_DIR%config\config.yaml'; $Shortcut.WorkingDirectory = '%CURRENT_DIR%'; $Shortcut.Description = 'AI Voice Assistant Settings'; $Shortcut.IconLocation = 'shell32.dll,70'; $Shortcut.Save()"

if %errorlevel% equ 0 (
    echo.
    echo Successfully created shortcuts!
    echo.
    echo Desktop shortcuts created:
    echo - AI Voice Assistant.lnk
    echo - AI Voice Assistant (Tray).lnk
    echo - Stop AI Assistant.lnk
    echo.
    echo Start Menu folder created: AI Voice Assistant
    echo - AI Voice Assistant.lnk
    echo - AI Voice Assistant (System Tray).lnk
    echo - Stop AI Assistant.lnk
    echo - Settings.lnk
) else (
    echo Failed to create some shortcuts.
)

echo.
pause
