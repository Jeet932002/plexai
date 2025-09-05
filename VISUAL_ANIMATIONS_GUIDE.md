# 🎨 Siri-like Visual Animation Guide

## Overview

Your AI Voice Assistant now includes **beautiful visual animations** similar to Siri that appear when the assistant is activated! The interface provides smooth, animated feedback for all voice interactions.

## ✨ What's New

### 🎭 **Visual Interface Features:**
- **Siri-style wave animation** - Animated wave patterns like iOS Siri
- **Multiple animation styles** - Siri, wave, pulse, orb effects  
- **State-based animations** - Different visuals for listening, thinking, speaking
- **Smooth color transitions** - iOS-like blue, red, and gradient colors
- **Speech pulse feedback** - Animation intensity matches speech output
- **Multilingual messages** - Display text in any supported language
- **Auto-hide functionality** - Animation disappears after responses
- **Draggable window** - Move the animation around your screen
- **Always on top** - Stays visible over other applications
- **Rounded corners** - Modern Windows 11 styling

### 🎯 **Animation States:**

| State | Description | Visual Effect | Color |
|-------|-------------|---------------|-------|
| **Listening** | Wake word detected | Fast pulsing waves | Red (`#FF3B30`) |
| **Thinking** | Processing command | Gentle wave motion | Light blue (`#5AC8FA`) |
| **Speaking** | AI responding | Intense wave pulses | iOS blue (`#007AFF`) |
| **Error** | Something went wrong | Erratic patterns | Red/pink (`#FF6B6B`) |

## 🚀 How It Works

### **Automatic Activation:**
1. **Say wake word** → Red pulsing animation appears
2. **Give command** → Animation turns blue (thinking)  
3. **AI responds** → Intense blue pulses with speech
4. **Complete** → Animation auto-hides after 3 seconds

### **Visual Feedback Flow:**
```
🎤 "Hey assistant" 
     ↓
🔴 Red listening animation appears
     ↓
🗣️ "Open Plex"
     ↓  
🔵 Blue thinking animation
     ↓
💬 AI responds: "Opening Plex..."
     ↓
🔵 Intense blue speaking pulses
     ↓
✨ Animation fades away
```

## 🎨 Animation Styles

### 1. **Siri Style** (Default)
- Multiple wave lines with different frequencies
- Central orb that pulses
- Fades at edges for natural look
- Dynamic amplitude based on state

### 2. **Wave Style**  
- Flowing sine waves across screen
- Multiple layered waves
- Smooth continuous motion
- Overlapping frequencies

### 3. **Pulse Style**
- Concentric circles expanding outward
- Pulsing rhythm matches speech
- Opacity fades from center
- Clean geometric design

### 4. **Orb Style**
- Central glowing orb
- Floating particles around orb
- Gradient effects
- Orbital particle motion

## ⚙️ Configuration

### **Basic Settings** (config.yaml):
```yaml
visual_interface:
  enabled: true              # Enable/disable animations
  style: 'siri'              # siri, wave, pulse, orb
  primary_color: '#007AFF'    # iOS blue
  secondary_color: '#5AC8FA'  # Light blue  
  accent_color: '#FF3B30'     # Red for listening
  background_color: '#000000' # Black
  window_size: [400, 200]     # Width, height
  always_on_top: true         # Keep on top
  opacity: 0.9                # Transparency (0.0-1.0)
  auto_hide_delay: 3.0        # Auto-hide after seconds
  animation_speed: 60         # Frames per second
```

### **Advanced Customization:**
```yaml
visual_interface:
  # Color themes
  primary_color: '#FF6B6B'    # Custom red theme
  secondary_color: '#4ECDC4'  # Teal accent
  accent_color: '#45B7D1'     # Blue listening
  
  # Window behavior  
  window_size: [500, 250]     # Larger window
  opacity: 0.95               # More opaque
  auto_hide_delay: 5.0        # Longer display time
  
  # Animation tuning
  animation_speed: 45         # Smoother/slower
  wave_count: 9               # More wave lines
  pulse_intensity: 0.5        # Stronger pulses
```

## 🎮 Usage Examples

### **English Commands:**
```
You: "Hey assistant"
🔴 Red listening animation appears

You: "What time is it?"  
🔵 Blue thinking animation
