"""
AI Voice Assistant System Tray Integration
Provides a system tray icon for controlling the assistant
"""

import sys
import os
import threading
import time
from pathlib import Path

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

try:
    from pystray import Icon, Menu, MenuItem
    from PIL import Image
    import win32gui
    import win32con
except ImportError:
    print("Required packages not installed. Please install: pip install pystray pillow")
    sys.exit(1)

from main import AIVoiceAssistant

class VoiceAssistantTray:
    def __init__(self):
        self.assistant = None
        self.assistant_thread = None
        self.is_running = False
        
        # Create system tray icon
        self.create_icon()
        
    def create_icon(self):
        """Create the system tray icon"""
        # Create a simple icon (you can replace with a custom image)
        image = self.create_default_icon()
        
        # Create menu
        menu = Menu(
            MenuItem("AI Voice Assistant", self.show_about, enabled=False),
            Menu.SEPARATOR,
            MenuItem("Start Assistant", self.start_assistant, enabled=not self.is_running),
            MenuItem("Stop Assistant", self.stop_assistant, enabled=self.is_running),
            Menu.SEPARATOR,
            MenuItem("Test Components", self.test_components),
            MenuItem("Show Logs", self.show_logs),
            Menu.SEPARATOR,
            MenuItem("Settings", self.show_settings),
            Menu.SEPARATOR,
            MenuItem("Exit", self.quit_application)
        )
        
        self.icon = Icon(
            name="AI Voice Assistant",
            icon=image,
            title="AI Voice Assistant",
            menu=menu
        )
    
    def create_default_icon(self):
        """Create a default icon image"""
        # Create a simple 32x32 icon
        from PIL import Image, ImageDraw
        
        image = Image.new('RGB', (32, 32), color='blue')
        draw = ImageDraw.Draw(image)
        
        # Draw a simple microphone icon
        draw.ellipse([10, 8, 22, 20], fill='white')
        draw.rectangle([15, 20, 17, 24], fill='white')
        draw.rectangle([12, 24, 20, 26], fill='white')
        
        return image
    
    def start_assistant(self, icon, item):
        """Start the voice assistant"""
        if not self.is_running:
            try:
                self.assistant = AIVoiceAssistant()
                self.assistant_thread = threading.Thread(target=self.run_assistant, daemon=True)
                self.assistant_thread.start()
                self.is_running = True
                self.update_menu()
                self.show_notification("AI Voice Assistant started successfully!")
            except Exception as e:
                self.show_notification(f"Failed to start assistant: {e}")
    
    def stop_assistant(self, icon, item):
        """Stop the voice assistant"""
        if self.is_running and self.assistant:
            try:
                self.assistant.shutdown()
                self.is_running = False
                self.assistant = None
                self.update_menu()
                self.show_notification("AI Voice Assistant stopped")
            except Exception as e:
                self.show_notification(f"Error stopping assistant: {e}")
    
    def run_assistant(self):
        """Run the assistant in background thread"""
        try:
            if self.assistant.test_components():
                self.assistant.start()
        except Exception as e:
            self.show_notification(f"Assistant error: {e}")
            self.is_running = False
            self.update_menu()
    
    def test_components(self, icon, item):
        """Test assistant components"""
        try:
            if not self.assistant:
                temp_assistant = AIVoiceAssistant()
            else:
                temp_assistant = self.assistant
                
            if temp_assistant.test_components():
                self.show_notification("All components working correctly!")
            else:
                self.show_notification("Some components have issues. Check logs.")
        except Exception as e:
            self.show_notification(f"Test failed: {e}")
    
    def show_logs(self, icon, item):
        """Open log file"""
        log_file = Path(__file__).parent / 'logs' / 'assistant.log'
        if log_file.exists():
            os.startfile(str(log_file))
        else:
            self.show_notification("Log file not found")
    
    def show_settings(self, icon, item):
        """Open settings file"""
        config_file = Path(__file__).parent / 'config' / 'config.yaml'
        if config_file.exists():
            os.startfile(str(config_file))
        else:
            self.show_notification("Config file not found")
    
    def show_about(self, icon, item):
        """Show about dialog"""
        pass  # This is disabled in menu
    
    def quit_application(self, icon, item):
        """Quit the application"""
        if self.is_running:
            self.stop_assistant(icon, item)
        icon.stop()
        sys.exit(0)
    
    def update_menu(self):
        """Update menu based on current state"""
        menu = Menu(
            MenuItem("AI Voice Assistant", self.show_about, enabled=False),
            Menu.SEPARATOR,
            MenuItem("Start Assistant", self.start_assistant, enabled=not self.is_running),
            MenuItem("Stop Assistant", self.stop_assistant, enabled=self.is_running),
            Menu.SEPARATOR,
            MenuItem("Test Components", self.test_components),
            MenuItem("Show Logs", self.show_logs),
            Menu.SEPARATOR,
            MenuItem("Settings", self.show_settings),
            Menu.SEPARATOR,
            MenuItem("Exit", self.quit_application)
        )
        self.icon.menu = menu
    
    def show_notification(self, message, title="AI Voice Assistant"):
        """Show system notification"""
        try:
            self.icon.notify(message, title)
        except:
            # Fallback to console if notifications fail
            print(f"{title}: {message}")
    
    def run(self):
        """Run the system tray application"""
        self.icon.run()

def main():
    """Main entry point"""
    print("Starting AI Voice Assistant System Tray...")
    
    # Change to script directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    try:
        tray = VoiceAssistantTray()
        tray.run()
    except KeyboardInterrupt:
        print("Shutting down...")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    main()
