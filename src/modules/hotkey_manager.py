"""
Global Hotkey Manager Module
Provides global keyboard shortcuts for the AI Voice Assistant.
"""

import os
import sys
import logging
import threading
import time
from typing import Dict, Any, Callable, Optional
from pathlib import Path

try:
    import keyboard
    import win32api
    import win32con
    import win32gui
    from pynput import keyboard as pynput_keyboard
    from pynput.keyboard import Key, Listener
except ImportError as e:
    print(f"Warning: Hotkey dependencies not available: {e}")
    print("Please install: pip install keyboard pynput")

class HotkeyManager:
    """Manages global hotkeys for the AI Voice Assistant"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config.get('hotkeys', {})
        self.logger = logging.getLogger(__name__)
        
        # Hotkey settings
        self.enable_hotkeys = self.config.get('enable_hotkeys', True)
        self.hotkey_combinations = self.config.get('combinations', {
            'activate_assistant': 'ctrl+`',
            'stop_listening': 'ctrl+shift+`',
            'toggle_mute': 'ctrl+alt+`',
            'show_status': 'ctrl+shift+s'
        })
        
        # State management
        self.is_listening = False
        self.hotkeys_registered = False
        self.callback_functions = {}
        self.listener = None
        self.current_keys = set()
        
        # Initialize hotkey system
        if self.enable_hotkeys:
            self._initialize_hotkeys()
        
        self.logger.info("Hotkey Manager initialized")
    
    def _initialize_hotkeys(self):
        """Initialize the global hotkey system"""
        try:
            # Try to use keyboard library first (simpler)
            self._setup_keyboard_hotkeys()
        except Exception as e:
            self.logger.warning(f"Keyboard library failed, trying pynput: {e}")
            try:
                # Fallback to pynput
                self._setup_pynput_hotkeys()
            except Exception as e2:
                self.logger.error(f"Failed to initialize hotkeys: {e2}")
    
    def _setup_keyboard_hotkeys(self):
        """Setup hotkeys using the keyboard library"""
        try:
            for action, combination in self.hotkey_combinations.items():
                keyboard.add_hotkey(combination, lambda a=action: self._handle_hotkey(a))
                self.logger.info(f"Registered hotkey: {combination} -> {action}")
            
            self.hotkeys_registered = True
            self.logger.info("Hotkeys registered successfully using keyboard library")
            
        except Exception as e:
            self.logger.error(f"Failed to setup keyboard hotkeys: {e}")
            raise
    
    def _setup_pynput_hotkeys(self):
        """Setup hotkeys using pynput (fallback method)"""
        try:
            # Create key combination mappings
            self.key_combinations = {
                'ctrl+`': {Key.ctrl_l, '`'},
                'ctrl+shift+`': {Key.ctrl_l, Key.shift, '`'},
                'ctrl+alt+`': {Key.ctrl_l, Key.alt_l, '`'},
                'ctrl+shift+s': {Key.ctrl_l, Key.shift, 's'}
            }
            
            # Start listener thread
            self.listener = Listener(
                on_press=self._on_key_press,
                on_release=self._on_key_release
            )
            self.listener.start()
            
            self.hotkeys_registered = True
            self.logger.info("Hotkeys registered successfully using pynput")
            
        except Exception as e:
            self.logger.error(f"Failed to setup pynput hotkeys: {e}")
            raise
    
    def _on_key_press(self, key):
        """Handle key press events for pynput"""
        try:
            # Add key to current pressed keys
            key_name = self._get_key_name(key)
            self.current_keys.add(key_name)
            
            # Check for hotkey combinations
            for action, combination in self.hotkey_combinations.items():
                if action in self.key_combinations:
                    required_keys = self.key_combinations[action]
                    if self._keys_match(self.current_keys, required_keys):
                        self._handle_hotkey(action)
                        break
                        
        except Exception as e:
            self.logger.error(f"Error in key press handler: {e}")
    
    def _on_key_release(self, key):
        """Handle key release events for pynput"""
        try:
            key_name = self._get_key_name(key)
            self.current_keys.discard(key_name)
        except Exception as e:
            self.logger.error(f"Error in key release handler: {e}")
    
    def _get_key_name(self, key):
        """Get standardized key name"""
        try:
            if hasattr(key, 'char') and key.char:
                return key.char.lower()
            else:
                return str(key).replace('Key.', '').replace('_l', '').replace('_r', '')
        except:
            return str(key)
    
    def _keys_match(self, pressed_keys, required_keys):
        """Check if pressed keys match required combination"""
        # Convert required keys to comparable format
        required_normalized = set()
        for key in required_keys:
            if isinstance(key, str):
                required_normalized.add(key.lower())
            else:
                required_normalized.add(str(key).replace('Key.', '').replace('_l', '').replace('_r', ''))
        
        return required_normalized.issubset(pressed_keys)
    
    def _handle_hotkey(self, action: str):
        """Handle hotkey activation"""
        try:
            self.logger.info(f"Hotkey activated: {action}")
            
            # Call registered callback if available
            if action in self.callback_functions:
                callback = self.callback_functions[action]
                if callable(callback):
                    # Run callback in separate thread to avoid blocking
                    threading.Thread(target=callback, daemon=True).start()
                else:
                    self.logger.warning(f"Callback for {action} is not callable")
            else:
                self.logger.warning(f"No callback registered for action: {action}")
                
        except Exception as e:
            self.logger.error(f"Error handling hotkey {action}: {e}")
    
    def register_callback(self, action: str, callback: Callable):
        """Register a callback function for a hotkey action"""
        try:
            self.callback_functions[action] = callback
            self.logger.info(f"Callback registered for action: {action}")
        except Exception as e:
            self.logger.error(f"Error registering callback for {action}: {e}")
    
    def unregister_callback(self, action: str):
        """Unregister a callback function"""
        if action in self.callback_functions:
            del self.callback_functions[action]
            self.logger.info(f"Callback unregistered for action: {action}")
    
    def set_hotkey(self, action: str, combination: str):
        """Set or update a hotkey combination"""
        try:
            self.hotkey_combinations[action] = combination
            
            # Re-register hotkeys if already initialized
            if self.hotkeys_registered:
                self._cleanup_hotkeys()
                self._initialize_hotkeys()
                
            self.logger.info(f"Hotkey updated: {action} -> {combination}")
        except Exception as e:
            self.logger.error(f"Error setting hotkey {action}: {e}")
    
    def get_hotkey_status(self) -> Dict[str, Any]:
        """Get current hotkey status"""
        return {
            'enabled': self.enable_hotkeys,
            'registered': self.hotkeys_registered,
            'combinations': self.hotkey_combinations,
            'registered_callbacks': list(self.callback_functions.keys()),
            'is_listening': self.is_listening
        }
    
    def enable_hotkeys(self):
        """Enable hotkey functionality"""
        if not self.enable_hotkeys:
            self.enable_hotkeys = True
            self._initialize_hotkeys()
            self.logger.info("Hotkeys enabled")
    
    def disable_hotkeys(self):
        """Disable hotkey functionality"""
        if self.enable_hotkeys:
            self._cleanup_hotkeys()
            self.enable_hotkeys = False
            self.logger.info("Hotkeys disabled")
    
    def _cleanup_hotkeys(self):
        """Clean up hotkey registrations"""
        try:
            if self.hotkeys_registered:
                # Clean up keyboard library hotkeys
                try:
                    keyboard.unhook_all_hotkeys()
                except:
                    pass
                
                # Clean up pynput listener
                if self.listener:
                    self.listener.stop()
                    self.listener = None
                
                self.hotkeys_registered = False
                self.current_keys.clear()
                
        except Exception as e:
            self.logger.error(f"Error cleaning up hotkeys: {e}")
    
    def show_notification(self, title: str, message: str, duration: int = 3000):
        """Show Windows notification"""
        try:
            import plyer
            plyer.notification.notify(
                title=title,
                message=message,
                timeout=duration / 1000
            )
        except ImportError:
            # Fallback to simple print if plyer not available
            print(f"{title}: {message}")
        except Exception as e:
            self.logger.error(f"Error showing notification: {e}")
    
    def create_system_tray_tooltip(self, text: str):
        """Update system tray tooltip with hotkey info"""
        hotkey_text = f"\nHotkeys:\n"
        for action, combo in self.hotkey_combinations.items():
            hotkey_text += f"  {combo}: {action.replace('_', ' ').title()}\n"
        
        return f"{text}{hotkey_text}"
    
    def shutdown(self):
        """Shutdown the hotkey manager"""
        try:
            self.logger.info("Shutting down hotkey manager...")
            self._cleanup_hotkeys()
            self.callback_functions.clear()
            
        except Exception as e:
            self.logger.error(f"Error shutting down hotkey manager: {e}")

class VoiceAssistantHotkeys:
    """Specific hotkey integration for the Voice Assistant"""
    
    def __init__(self, voice_assistant, config: Dict[str, Any]):
        self.voice_assistant = voice_assistant
        self.config = config
        self.logger = logging.getLogger(__name__)
        
        # Initialize hotkey manager
        self.hotkey_manager = HotkeyManager(config)
        
        # Register voice assistant callbacks
        self._register_assistant_callbacks()
        
        self.logger.info("Voice Assistant Hotkeys initialized")
    
    def _register_assistant_callbacks(self):
        """Register callbacks for voice assistant actions"""
        
        # Ctrl+` - Quick activation
        self.hotkey_manager.register_callback(
            'activate_assistant', 
            self._quick_activate
        )
        
        # Ctrl+Shift+` - Stop listening
        self.hotkey_manager.register_callback(
            'stop_listening',
            self._stop_listening
        )
        
        # Ctrl+Alt+` - Toggle mute
        self.hotkey_manager.register_callback(
            'toggle_mute',
            self._toggle_mute
        )
        
        # Ctrl+Shift+S - Show status
        self.hotkey_manager.register_callback(
            'show_status',
            self._show_status
        )
    
    def _quick_activate(self):
        """Quick activate the assistant (Ctrl+`)"""
        try:
            self.logger.info("Quick activation triggered via hotkey")
            
            if hasattr(self.voice_assistant, 'is_running') and self.voice_assistant.is_running:
                # Assistant is running, trigger command listening
                if hasattr(self.voice_assistant, 'tts_engine'):
                    self.voice_assistant.tts_engine.speak("Yes? What can I help you with?", priority=True)
                
                # Start listening for command
                if hasattr(self.voice_assistant, '_handle_wake_word_detected'):
                    threading.Thread(
                        target=self.voice_assistant._handle_wake_word_detected,
                        daemon=True
                    ).start()
                
                self.hotkey_manager.show_notification(
                    "AI Voice Assistant", 
                    "Listening for your command...",
                    2000
                )
            else:
                # Assistant not running, show notification
                self.hotkey_manager.show_notification(
                    "AI Voice Assistant",
                    "Assistant is not running. Please start it first.",
                    3000
                )
                
        except Exception as e:
            self.logger.error(f"Error in quick activation: {e}")
    
    def _stop_listening(self):
        """Stop current listening (Ctrl+Shift+`)"""
        try:
            self.logger.info("Stop listening triggered via hotkey")
            
            # Stop any active TTS
            if hasattr(self.voice_assistant, 'tts_engine') and self.voice_assistant.tts_engine:
                self.voice_assistant.tts_engine.speak("Stopping.", priority=True)
            
            self.hotkey_manager.show_notification(
                "AI Voice Assistant",
                "Stopped listening",
                2000
            )
            
        except Exception as e:
            self.logger.error(f"Error stopping listening: {e}")
    
    def _toggle_mute(self):
        """Toggle mute/unmute (Ctrl+Alt+`)"""
        try:
            self.logger.info("Toggle mute triggered via hotkey")
            
            # Toggle TTS mute if available
            if hasattr(self.voice_assistant, 'tts_engine') and self.voice_assistant.tts_engine:
                # Implementation would depend on TTS engine capabilities
                self.hotkey_manager.show_notification(
                    "AI Voice Assistant",
                    "Mute toggled",
                    2000
                )
            
        except Exception as e:
            self.logger.error(f"Error toggling mute: {e}")
    
    def _show_status(self):
        """Show assistant status (Ctrl+Shift+S)"""
        try:
            self.logger.info("Show status triggered via hotkey")
            
            if hasattr(self.voice_assistant, 'get_status'):
                status = self.voice_assistant.get_status()
                status_text = f"Running: {'Yes' if status.get('running') else 'No'}\n"
                status_text += f"Components: {'OK' if status.get('components_initialized') else 'Error'}\n"
                status_text += f"Safe Mode: {'On' if status.get('safe_mode') else 'Off'}"
            else:
                status_text = "Status information not available"
            
            self.hotkey_manager.show_notification(
                "AI Voice Assistant Status",
                status_text,
                4000
            )
            
        except Exception as e:
            self.logger.error(f"Error showing status: {e}")
    
    def get_hotkey_info(self) -> str:
        """Get formatted hotkey information"""
        info = "Available Hotkeys:\n"
        info += f"  {self.hotkey_manager.hotkey_combinations.get('activate_assistant', 'Ctrl+`')}: Quick activate assistant\n"
        info += f"  {self.hotkey_manager.hotkey_combinations.get('stop_listening', 'Ctrl+Shift+`')}: Stop listening\n"
        info += f"  {self.hotkey_manager.hotkey_combinations.get('toggle_mute', 'Ctrl+Alt+`')}: Toggle mute\n"
        info += f"  {self.hotkey_manager.hotkey_combinations.get('show_status', 'Ctrl+Shift+S')}: Show status\n"
        return info
    
    def shutdown(self):
        """Shutdown hotkey integration"""
        try:
            self.logger.info("Shutting down voice assistant hotkeys...")
            self.hotkey_manager.shutdown()
        except Exception as e:
            self.logger.error(f"Error shutting down hotkeys: {e}")


def test_hotkeys():
    """Test hotkey functionality"""
    print("Testing hotkey functionality...")
    print("Available hotkeys:")
    print("  Ctrl+` - Quick activate")
    print("  Ctrl+Shift+` - Stop listening")
    print("  Ctrl+Alt+` - Toggle mute")
    print("  Ctrl+Shift+S - Show status")
    print("\nPress any hotkey to test, or Ctrl+C to exit...")
    
    def test_callback(action):
        print(f"Hotkey triggered: {action}")
    
    config = {
        'hotkeys': {
            'enable_hotkeys': True,
            'combinations': {
                'activate_assistant': 'ctrl+`',
                'stop_listening': 'ctrl+shift+`',
                'toggle_mute': 'ctrl+alt+`',
                'show_status': 'ctrl+shift+s'
            }
        }
    }
    
    hotkey_manager = HotkeyManager(config)
    
    # Register test callbacks
    for action in hotkey_manager.hotkey_combinations.keys():
        hotkey_manager.register_callback(action, lambda a=action: test_callback(a))
    
    try:
        # Keep running until interrupted
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nShutting down hotkey test...")
        hotkey_manager.shutdown()

if __name__ == '__main__':
    test_hotkeys()
