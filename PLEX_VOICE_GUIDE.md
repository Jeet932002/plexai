# 🎬 Plex Voice Control Guide

## Overview

Your AI Voice Assistant now includes comprehensive **Plex Media Server control** with multilingual support! You can control Plex using voice commands in English, Hindi, Bengali, and other Indian languages.

## 🚀 Quick Start

### 1. Basic Setup
```bash
# Install the keyboard control dependency (optional)
pip install pyautogui

# Test the Plex integration
python test_plex_voice.py
```

### 2. Simple Voice Commands

**🗣️ English Commands:**
- `"Hey assistant, open plex"`
- `"Hey assistant, plex play"`
- `"Hey assistant, plex pause"`
- `"Hey assistant, search avengers"`
- `"Hey assistant, close plex"`

**🗣️ Hindi Commands:**
- `"Hey assistant, plex kholo"` (प्लेक्स खोलो)
- `"Hey assistant, chalao"` (चलाओ)
- `"Hey assistant, roko"` (रोको)
- `"Hey assistant, plex band karo"` (प्लेक्स बंद करो)

**🗣️ Bengali Commands:**
- `"Hey assistant, plex khol"` (প্লেক্স খোল)
- `"Hey assistant, chalao"` (চালাও)
- `"Hey assistant, thamao"` (থামাও)

## 🎤 Complete Voice Commands

### Application Control
| Action | English | Hindi | Bengali |
|--------|---------|--------|---------|
| **Open** | `"open plex"`, `"start plex"`, `"activate plex"` | `"plex kholo"`, `"plex chalu karo"` | `"plex khol"`, `"plex chalu kor"` |
| **Close** | `"close plex"`, `"quit plex"` | `"plex band karo"` | `"plex bondho kor"` |

### Playback Control
| Action | English | Hindi | Bengali |
|--------|---------|--------|---------|
| **Play** | `"play"`, `"start playing"`, `"resume"` | `"chalao"`, `"play karo"`, `"shuru karo"` | `"chalao"`, `"play kor"` |
| **Pause** | `"pause"`, `"pause playback"`, `"stop"` | `"roko"`, `"pause karo"`, `"ruko"` | `"thamao"`, `"pause kor"` |
| **Next** | `"next"`, `"skip"`, `"next episode"` | `"agla"`, `"aage"` | `"porer"`, `"egiye"` |
| **Previous** | `"previous"`, `"back"`, `"previous episode"` | `"pichla"`, `"peeche"` | `"ager"`, `"pichiye"` |

### Volume Control
| Action | English | Hindi | Bengali |
|--------|---------|--------|---------|
| **Volume Up** | `"volume up"`, `"louder"` | `"awaz badhao"`, `"tej karo"` | `"awaz barhan"` |
| **Volume Down** | `"volume down"`, `"quieter"` | `"awaz kam karo"`, `"dhima karo"` | `"awaz kam kor"` |
| **Mute** | `"mute"`, `"silence"` | `"band karo"`, `"chup"` | `"bondho kor"` |

### Content Search
| Action | English | Hindi | Bengali |
|--------|---------|--------|---------|
| **Search** | `"search movies"`, `"find avengers"` | `"khojo movies"`, `"dhundho avengers"` | `"khuj movies"` |

## 🔧 Configuration

### Basic Configuration (config.yaml)
```yaml
plex:
  server_url: 'http://localhost:32400'  # Your Plex server URL
  token: ''  # Optional: Your Plex authentication token
  client_name: 'AI Voice Assistant'
```

### Advanced Configuration
```yaml
plex:
  server_url: 'http://your-server-ip:32400'
  token: 'your-plex-token-here'  # For full API control
  client_name: 'AI Voice Assistant'
  
  # Timeout settings
  api_timeout: 5
  launch_timeout: 3
  
  # Fallback options
  enable_web_fallback: true
  enable_keyboard_control: true
```

## 🌟 Features

### ✅ Multi-Language Support
- **English (US)**: Full command recognition
- **Hindi**: Native Devanagari + Romanized commands
- **Bengali**: Native Bengali script + Romanized
- **More languages**: Tamil, Telugu, Marathi, Gujarati, etc.

### ✅ Smart Detection
- **Auto-detect** Plex installation location
- **Multiple fallback** methods for launching
- **Process monitoring** to track Plex status
- **Window management** to bring Plex to foreground

### ✅ Control Methods
1. **API Control**: Direct Plex Media Server API (requires token)
2. **Keyboard Shortcuts**: Simulated key presses when Plex is running
3. **Web Interface**: Opens Plex web interface as fallback
4. **System Integration**: Uses Windows system calls

### ✅ Robust Fallbacks
- No Plex installed? → Opens web interface
- No API token? → Uses keyboard shortcuts
- Server down? → Launches local application
- App won't start? → Tries Microsoft Store version

## 🧪 Testing

### Run the Test Suite
```bash
python test_plex_voice.py
```

### Interactive Testing
```bash
# Test individual commands
python src/modules/plex_integration.py
```

### Test with Full Assistant
```bash
# Run the full multilingual assistant
python src/multilingual_main.py
```

## 🔍 Troubleshooting

### Common Issues

#### 1. "Plex executable not found"
**Solutions:**
- Install Plex Media Player or Plex Desktop app
- Add Plex to your system PATH
- Configure custom path in config.yaml
- Use web interface fallback

#### 2. "API commands not working"
**Solutions:**
- Get your Plex token from Plex settings
- Add token to config.yaml
- Check server URL is correct
- Ensure Plex Media Server is running

#### 3. "Keyboard shortcuts not working"
**Solutions:**
- Install PyAutoGUI: `pip install pyautogui`
- Ensure Plex window is active
- Check Windows permissions for automation
- Try manual keyboard shortcuts first

#### 4. "Voice commands not recognized"
**Solutions:**
- Check microphone settings
- Test with basic English commands first
- Verify language detection is working
- Use exact command phrases from the guide

### Debug Commands
```bash
# Test Plex status
python -c "from src.modules.plex_integration import PlexController; plex = PlexController({}); print(plex.get_plex_status())"

# Test process detection
python -c "from src.modules.plex_integration import PlexController; plex = PlexController({}); print('Running:', plex.is_plex_running())"

# Test voice command processing
python -c "from src.modules.plex_integration import PlexController; plex = PlexController({}); print(plex.process_voice_command('open plex'))"
```

## 🎯 Pro Tips

### 1. **Getting Your Plex Token**
1. Open Plex Web App → Settings → Account
2. Copy the token from the URL or use Plex API
3. Add to config.yaml for full functionality

### 2. **Custom Commands**
Add your own commands to config.yaml:
```yaml
plex:
  voice_commands:
    'en-US':
      'activate': ['hey plex', 'start my media center']
```

### 3. **Remote Control**
Configure for remote Plex servers:
```yaml
plex:
  server_url: 'http://192.168.1.100:32400'
  token: 'your-remote-token'
```

### 4. **Multiple Languages**
Switch between languages during conversation:
- Say `"switch to hindi"` then `"plex kholo"`
- Say `"বাংলায় বলুন"` then `"plex khol"`

## 🔮 Advanced Features

### Workflow Integration
Create custom workflows that include Plex control:
```bash
# Create a "Movie Night" workflow
"Hey assistant, create movie night workflow"
# Then: "start movie night" will open Plex, dim lights, etc.
```

### Scheduling
Schedule Plex operations:
```bash
"Hey assistant, schedule plex to start at 8 PM"
"Hey assistant, pause plex in 30 minutes"
```

### Smart Responses
The assistant provides intelligent feedback:
```bash
User: "open plex"
Assistant: "Plex is already running and brought to foreground"

User: "plex kholo" (Hindi)
Assistant: "प्लेक्स खोला जा रहा है" (Opening Plex)
```

## 🎉 Examples in Action

### English Conversation
```
User: "Hey assistant"
Assistant: "Yes, how can I help you?"
User: "Open Plex"
Assistant: "Plex launched successfully"
User: "Play"
Assistant: "Sent play command to Plex"
User: "Search for The Office"
Assistant: "Opened Plex search for: The Office"
```

### Hindi Conversation
```
User: "Hey assistant"
Assistant: "हां, मैं आपकी कैसे सहायता कर सकता हूं?"
User: "plex kholo"
Assistant: "प्लेक्स सफलतापूर्वक लॉन्च हुआ"
User: "chalao"
Assistant: "प्ले कमांड भेजा गया"
```

### Mixed Language
```
User: "Hey assistant"
Assistant: "Yes, how can I help you?"
User: "हिंदी में बोलें"
Assistant: "भाषा सफलतापूर्वक बदल गई।"
User: "plex kholo"
Assistant: "प्लेक्स खोला जा रहा है"
```

---

## 🎊 Success!

You now have **complete voice control over Plex** in multiple languages! Your AI assistant can:

✅ **Launch and close Plex** in any language  
✅ **Control playback** (play, pause, next, previous)  
✅ **Search content** with voice commands  
✅ **Manage volume** and muting  
✅ **Handle multiple languages** seamlessly  
✅ **Provide smart fallbacks** for different setups  
✅ **Give localized responses** in the command language  

**Just say:** `"Hey assistant, open plex"` or `"Hey assistant, plex kholo"` and enjoy hands-free media control! 🎬🎤

---

*Happy voice-controlled streaming! 🍿📺*
