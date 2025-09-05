# 🎤 PlexAI - Multilingual Voice Assistant

**PlexAI** is a powerful multilingual AI voice assistant with complete Plex media control and stunning Siri-like visual animations. Built for Windows with support for 17+ languages including all major Indian languages.

![PlexAI Demo](https://img.shields.io/badge/Status-Production%20Ready-brightgreen) ![Languages](https://img.shields.io/badge/Languages-17%2B-blue) ![Platform](https://img.shields.io/badge/Platform-Windows-lightblue)

## ✨ Key Features

🌍 **Multilingual Support** - Understand and respond in 17+ languages  
🎬 **Complete Plex Control** - Voice control for all Plex operations  
✨ **Siri-like Animations** - Beautiful visual feedback with state-based colors  
🤖 **AI Integration** - Powered by OpenRouter with context awareness  
🎯 **System Integration** - Control Windows applications and system  
🔒 **Safe Mode** - Built-in safety controls for system commands

## 📋 Requirements

- **Python 3.8+**
- **Windows 10/11** (recommended)
- **Microphone** (for voice input)
- **Speakers** (for voice output)
- **Plex Media Server** (optional, for media control)

## 🚀 Quick Start

### Option 1: Simple Launch (Windows)
```bash
# Double-click to run
PlexAI.bat
```

### Option 2: Python Launch
```bash
# Cross-platform launcher with checks
python PlexAI.py

# Direct launch
python src/plexai_main.py
```

## 🛠️ Installation

1. **Clone or download PlexAI**
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure OpenRouter API key** in `config/config.yaml`
4. **Launch PlexAI:**
   ```bash
   PlexAI.bat  # Windows
   python PlexAI.py  # Cross-platform
   ```

## 🎯 Usage Examples

### Basic Voice Commands
```
🎤 "Plex" → Activates PlexAI
🎤 "What time is it?" → System information
🎤 "Open calculator" → Launch applications
```

### Plex Media Control
```
🎤 "Open Plex" → Launch Plex Media Server
🎤 "Play" → Start/resume playback
🎤 "Pause" → Pause current media
🎤 "Search for The Office" → Find content
🎤 "Volume up" → Increase volume
🎤 "Close Plex" → Exit Plex
```

### Multilingual Commands
```
🎤 "प्लेक्स" (Hindi) → Activates PlexAI
🎤 "প্লেক্স" (Bengali) → Activates PlexAI
🎤 "प्लेक्स, समय क्या है?" (Hindi)
🎤 "প্লেক্স, সময় কত?" (Bengali)
```

## 🌍 Supported Languages

### Full Support (17+ Languages)
- **English**: en-US (USA), en-IN (India)
- **Hindi**: hi-IN (हिंदी)
- **Bengali**: bn-IN (বাংলা)
- **Telugu**: te-IN (తెలుగు)
- **Tamil**: ta-IN (தமிழ்)
- **Marathi**: mr-IN (मराठी)
- **Gujarati**: gu-IN (ગુજરાતી)
- **Kannada**: kn-IN (ಕನ್ನಡ)
- **Malayalam**: ml-IN (മലയാളം)
- **Punjabi**: pa-IN (ਪੰਜਾਬੀ)
- **Odia**: or-IN (ଓଡ଼ିଆ)
- **Assamese**: as-IN (অসমীয়া)
- **Urdu**: ur-IN (اردو)
- **Nepali**: ne-IN (नेपाली)

## 🎨 Visual Features

### Siri-like Animations
- 🔴 **Red pulsing** = Listening for commands
- 🔵 **Blue gentle** = Processing request
- 🔵 **Blue intense** = Speaking response
- 🔴 **Red erratic** = Error occurred

### Animation Styles
- **Siri** - iOS-style wave animations
- **Wave** - Smooth wave patterns
- **Pulse** - Rhythmic pulse effects
- **Orb** - Floating orb animations

## 🔧 Configuration

Edit `config/config.yaml` to customize:

```yaml
# PlexAI Configuration
plex:
  server_url: 'http://localhost:32400'
  token: 'your-plex-token'  # Optional
  client_name: 'PlexAI'

visual_interface:
  enabled: true
  style: 'siri'  # siri, wave, pulse, orb
  primary_color: '#007AFF'  # iOS blue
  
multilingual_voice_recognition:
  default_language: 'en-US'
  auto_detect_language: true
```

## 🚀 Start Using PlexAI

```bash
# Windows - Just double-click
PlexAI.bat

# Or run with Python
python PlexAI.py
```

**Say**: `"Plex, what can you do?"` and discover the power of multilingual voice control! 🎤✨

---

*Supporting India's linguistic diversity with cutting-edge AI technology.* 🇮🇳🤖

## License
MIT
