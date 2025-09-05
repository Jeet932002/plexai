# AI Voice Assistant - System Integration Guide

This guide explains how to integrate the AI Voice Assistant with your Windows system for seamless operation.

## Quick Start

The easiest way to integrate with your system is to run:
```batch
.\integrate_system.bat
```

This will set up everything automatically. However, you can also set up components individually as described below.

## Integration Components

### 1. Basic Startup Scripts

**`start_assistant.bat`** - Main startup script
- Checks Python installation
- Activates virtual environment
- Validates configuration
- Starts the assistant

**`stop_assistant.bat`** - Stop script
- Gracefully stops running assistant processes
- Safe termination without data loss

### 2. Desktop Integration

**`create_shortcuts.bat`** - Creates desktop and Start Menu shortcuts
- Desktop shortcuts for easy access
- Start Menu folder with all assistant tools
- Settings shortcut for quick configuration

### 3. System Startup Integration

**`add_to_startup.bat`** - Adds to Windows startup
- Creates startup shortcut
- Assistant starts automatically with Windows
- Can be managed through Task Manager > Startup

### 4. System Tray Integration

**`system_tray.py`** - System tray application
- Runs assistant in background
- System tray icon for control
- Right-click menu for start/stop/settings
- Notifications for status updates

### 5. Windows Service Integration

**`service_wrapper.py`** - Windows service wrapper
- Runs assistant as Windows service
- Automatic startup and recovery
- Service management through Services.msc
- Background operation without user login

**`install_service.bat`** - Service installation (Run as Administrator)
- Installs assistant as Windows service
- Configures automatic startup
- Service management commands

## Integration Options

### Option 1: Manual Startup (Recommended for testing)
```batch
# Start manually when needed
.\start_assistant.bat

# Stop when done
.\stop_assistant.bat
```

### Option 2: Desktop Integration
```batch
# Create shortcuts
.\create_shortcuts.bat

# Use desktop shortcuts to start/stop
```

### Option 3: Startup Integration
```batch
# Add to Windows startup
.\add_to_startup.bat

# Assistant will start with Windows
```

### Option 4: System Tray Mode
```batch
# Install system integration packages
pip install pystray pillow

# Run in system tray mode
python system_tray.py
```

### Option 5: Windows Service (Advanced)
```batch
# Run as Administrator
.\install_service.bat

# Manage through Services.msc or:
sc start AIVoiceAssistant
sc stop AIVoiceAssistant
```

## System Requirements for Integration

### Basic Requirements
- Windows 10/11
- Python 3.10+
- Microphone and speakers
- OpenRouter API key configured

### Additional Requirements for System Integration
- `pystray` - System tray integration
- `pillow` - Icon handling
- `pywin32` - Windows service integration
- Administrator privileges (for service installation)

### Installing Integration Packages
```batch
pip install pystray pillow pywin32
```

## Configuration for System Integration

### Environment Setup
1. Ensure `.env` file exists with your OpenRouter API key
2. Configure `config/config.yaml` for your preferences
3. Test basic functionality with `python start_assistant.py`

### Microphone Permissions
- Windows may prompt for microphone access
- Grant permission for voice recognition to work
- Check Privacy Settings > Microphone if issues occur

### Startup Behavior
- Safe mode is enabled by default
- Configure wake word in `.env` file
- Adjust voice sensitivity in `config.yaml`

## Managing the Integration

### Start Menu Integration
After running `create_shortcuts.bat`, you'll find:
- Start Menu > AI Voice Assistant folder
- Multiple launch options (console, tray, settings)
- Easy access to stop and configuration tools

### Windows Startup Management
- Task Manager > Startup tab
- Settings > Apps > Startup
- Direct shortcut management in Startup folder

### Service Management
If installed as a service:
```batch
# Service commands
sc start AIVoiceAssistant
sc stop AIVoiceAssistant
sc query AIVoiceAssistant

# Or use Services.msc GUI
```

## Troubleshooting

### Common Issues

**Assistant won't start:**
- Check Python installation: `python --version`
- Verify API key in `.env` file
- Check microphone permissions
- Review logs in `logs/assistant.log`

**System tray not working:**
- Install required packages: `pip install pystray pillow`
- Check for Windows display scaling issues
- Try running as administrator

**Service installation fails:**
- Run `install_service.bat` as Administrator
- Check Windows Service permissions
- Verify Python and dependencies are accessible

**Voice recognition not working:**
- Check microphone permissions in Windows Settings
- Test microphone with other applications
- Verify internet connection (uses Google Speech Recognition)

### Log Files
- Application logs: `logs/assistant.log`
- Service logs: Windows Event Viewer > Windows Logs > Application
- System integration logs: Check console output during setup

## Uninstalling Integration

To remove all system integration:
```batch
.\uninstall_integration.bat
```

This removes:
- Desktop shortcuts
- Start Menu entries
- Startup integration
- Windows service (if installed)

The application files remain and can be run manually.

## Security Considerations

### Permissions
- Microphone access for voice recognition
- File system access for command execution
- Network access for API communication
- Service installation requires Administrator rights

### Safe Mode
- Enabled by default to prevent destructive commands
- Configure restricted commands in `config.yaml`
- Review system integration permissions

### API Key Security
- Store OpenRouter API key in `.env` file (not in scripts)
- Restrict file permissions on `.env` file
- Never commit API keys to version control

## Advanced Integration

### Custom Wake Words
Edit `.env` file:
```
WAKE_WORD=your custom phrase
```

### Multiple Assistant Instances
- Each instance needs unique configuration
- Avoid conflicts with system resources
- Consider using different wake words

### Network Integration
- Assistant can be accessed remotely (with proper configuration)
- Consider firewall and security implications
- VPN recommended for remote access

## Support

For integration issues:
1. Check logs in `logs/` directory
2. Review Windows Event Viewer for service issues
3. Test individual components separately
4. Check microphone and Python installation
5. Verify OpenRouter API key and connectivity

The integration scripts provide detailed error messages and logging to help diagnose issues.
