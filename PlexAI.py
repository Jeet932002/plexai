#!/usr/bin/env python3
"""
PlexAI Launcher
Cross-platform launcher script for PlexAI - Multilingual Voice Assistant
"""

import os
import sys
import subprocess
import platform
from pathlib import Path
from typing import Optional

class PlexAILauncher:
    def __init__(self):
        self.app_dir = Path(__file__).parent
        self.main_app = self.app_dir / 'src' / 'plexai_main.py'
        self.config_file = self.app_dir / 'config' / 'config.yaml'
        
    def check_python(self) -> bool:
        """Check if Python is properly installed."""
        try:
            version_info = sys.version_info
            if version_info.major < 3 or (version_info.major == 3 and version_info.minor < 8):
                print(f"ERROR: Python 3.8+ required. Found: {sys.version}")
                return False
            return True
        except Exception as e:
            print(f"ERROR: Python check failed: {e}")
            return False
    
    def check_files(self) -> bool:
        """Check if required files exist."""
        if not self.config_file.exists():
            print(f"ERROR: Configuration file not found: {self.config_file}")
            print("Please ensure PlexAI is properly configured")
            return False
        
        if not self.main_app.exists():
            print(f"ERROR: PlexAI application not found: {self.main_app}")
            return False
        
        return True
    
    def check_dependencies(self) -> bool:
        """Check if required dependencies are installed."""
        required_packages = [
            ('speech_recognition', 'speech_recognition'),
            ('pyttsx3', 'pyttsx3'),
            ('requests', 'requests'),
            ('pynput', 'pynput'),
            ('pyautogui', 'PyAutoGUI'),
            ('langdetect', 'langdetect'),
            ('textblob', 'textblob'),
            ('colorlog', 'colorlog'),
            ('yaml', 'pyyaml')
        ]
        
        missing_packages = []
        for import_name, package_name in required_packages:
            try:
                __import__(import_name.replace('-', '_'))
            except ImportError:
                missing_packages.append(package_name)
        
        if missing_packages:
            print("ERROR: Missing required packages:")
            for package in missing_packages:
                print(f"  - {package}")
            print("\nTo install missing packages, run:")
            print(f"  pip install {' '.join(missing_packages)}")
            return False
        
        return True
    
    def display_welcome(self):
        """Display welcome message."""
        print("=" * 50)
        print("  PlexAI - Multilingual Voice Assistant")
        print("  Complete voice control with Plex media")
        print("=" * 50)
        print()
        
        print("System Information:")
        print(f"  Platform: {platform.system()} {platform.release()}")
        print(f"  Python: {sys.version.split()[0]}")
        print(f"  Working Directory: {self.app_dir}")
        print()
        
        print("Available Commands:")
        print("  Voice Activation:")
        print("    - 'Plex' (English)")
        print("    - 'प्लेक्स' (Hindi)")
        print("    - 'প্লেক্স' (Bengali)")
        print("    - And 14+ other languages!")
        print()
        
        print("  Plex Media Control:")
        print("    - 'Open Plex' or 'plex kholo'")
        print("    - 'Play', 'Pause', 'Next', 'Previous'")
        print("    - 'Volume up/down', 'Search movies'")
        print("    - 'Close plex'")
        print()
        
        print("  System Commands:")
        print("    - 'What time is it?'")
        print("    - 'Open application'")
        print("    - 'System information'")
        print()
        
        print("Visual Features:")
        print("  - Siri-like animations with state feedback")
        print("  - Red pulsing = Listening")
        print("  - Blue gentle = Processing")
        print("  - Blue intense = Speaking")
        print()
    
    def launch(self) -> int:
        """Launch PlexAI application."""
        # Change to app directory
        os.chdir(self.app_dir)
        
        # Display welcome
        self.display_welcome()
        
        # Pre-flight checks
        if not self.check_python():
            return 1
        
        if not self.check_files():
            return 1
        
        print("Checking dependencies...")
        if not self.check_dependencies():
            return 1
        
        print("✓ All checks passed!")
        print()
        print("Starting PlexAI...")
        print("=" * 50)
        
        try:
            # Launch the main application
            result = subprocess.run([sys.executable, str(self.main_app)], 
                                  capture_output=False)
            return result.returncode
            
        except KeyboardInterrupt:
            print("\n\nPlexAI interrupted by user")
            return 0
        except Exception as e:
            print(f"\nERROR: Failed to launch PlexAI: {e}")
            return 1

def main():
    """Main entry point."""
    launcher = PlexAILauncher()
    return_code = launcher.launch()
    
    if return_code != 0:
        print(f"\nPlexAI exited with error code {return_code}")
        if platform.system() == "Windows":
            input("Press Enter to continue...")
    
    return return_code

if __name__ == "__main__":
    sys.exit(main())
