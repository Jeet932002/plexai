"""
Plex Integration Module
Provides voice control for Plex Media Server operations.
"""

import subprocess
import psutil
import os
import logging
import requests
import json
import time
from typing import Dict, Any, List, Optional, Tuple
import webbrowser
from pathlib import Path

class PlexController:
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Plex Controller.
        
        Args:
            config: Configuration dictionary containing Plex settings
        """
        self.config = config.get('plex', {})
        self.logger = logging.getLogger(__name__)
        
        # Plex configuration
        self.plex_server_url = self.config.get('server_url', 'http://localhost:32400')
        self.plex_token = self.config.get('token', '')
        self.plex_client_name = self.config.get('client_name', 'AI Voice Assistant')
        
        # Common Plex application paths
        self.plex_paths = [
            # Plex Media Player paths
            r"C:\Program Files\Plex\Plex Media Player\PlexMediaPlayer.exe",
            r"C:\Program Files (x86)\Plex\Plex Media Player\PlexMediaPlayer.exe",
            r"C:\Users\{}\AppData\Local\Plex Media Player\PlexMediaPlayer.exe".format(os.getenv('USERNAME')),
            
            # Plex Desktop App paths
            r"C:\Program Files\Plex\Plex\Plex.exe",
            r"C:\Program Files (x86)\Plex\Plex\Plex.exe",
            r"C:\Users\{}\AppData\Local\Plex\Plex.exe".format(os.getenv('USERNAME')),
            
            # Plex from Microsoft Store
            r"C:\Program Files\WindowsApps\*Plex*\Plex.exe",
        ]
        
        # Detect installed Plex application
        self.plex_executable = self._find_plex_executable()
        
        # Supported voice commands in multiple languages
        self.plex_commands = {
            'en-US': {
                'activate': ['open plex', 'start plex', 'launch plex', 'activate plex', 'plex'],
                'play': ['play', 'start playing', 'resume', 'continue'],
                'pause': ['pause', 'pause playback', 'stop'],
                'next': ['next', 'skip', 'next track', 'next episode'],
                'previous': ['previous', 'back', 'previous track', 'previous episode'],
                'volume_up': ['volume up', 'louder', 'increase volume'],
                'volume_down': ['volume down', 'quieter', 'decrease volume', 'lower volume'],
                'mute': ['mute', 'silence'],
                'unmute': ['unmute', 'sound on'],
                'search': ['search', 'find', 'look for'],
                'close': ['close plex', 'exit plex', 'quit plex']
            },
            'hi-IN': {
                'activate': ['प्लेक्स खोलो', 'प्लेक्स चालू करो', 'plex kholo', 'plex chalu karo'],
                'play': ['चलाओ', 'प्ले करो', 'शुरू करो', 'chalao', 'play karo'],
                'pause': ['रोको', 'पॉज करो', 'रुको', 'roko', 'pause karo'],
                'next': ['अगला', 'आगे', 'अगला गाना', 'agla', 'aage'],
                'previous': ['पिछला', 'पीछे', 'पिछला गाना', 'pichla', 'peeche'],
                'volume_up': ['आवाज बढ़ाओ', 'तेज़ करो', 'awaz badhao'],
                'volume_down': ['आवाज कम करो', 'धीमा करो', 'awaz kam karo'],
                'mute': ['बंद करो', 'चुप', 'band karo'],
                'close': ['प्लेक्स बंद करो', 'plex band karo']
            },
            'bn-IN': {
                'activate': ['প্লেক্স খোল', 'প্লেক্স চালু কর', 'plex khol', 'plex chalu kor'],
                'play': ['চালাও', 'প্লে কর', 'শুরু কর', 'chalao', 'play kor'],
                'pause': ['থামাও', 'পজ কর', 'thamao', 'pause kor'],
                'next': ['পরের', 'এগিয়ে', 'পরের গান', 'porer', 'egiye'],
                'previous': ['আগের', 'পিছিয়ে', 'আগের গান', 'ager', 'pichiye'],
                'close': ['প্লেক্স বন্ধ কর', 'plex bondho kor']
            }
        }
        
        self.logger.info("Plex Controller initialized")
        if self.plex_executable:
            self.logger.info(f"Plex executable found at: {self.plex_executable}")
        else:
            self.logger.warning("Plex executable not found in common locations")
    
    def _find_plex_executable(self) -> Optional[str]:
        """Find the Plex executable on the system."""
        for path in self.plex_paths:
            # Handle wildcard paths
            if '*' in path:
                import glob
                matching_paths = glob.glob(path)
                for match in matching_paths:
                    if os.path.exists(match):
                        return match
            else:
                if os.path.exists(path):
                    return path
        
        # Try to find in PATH
        try:
            result = subprocess.run(['where', 'plex'], capture_output=True, text=True, shell=True)
            if result.returncode == 0:
                return result.stdout.strip().split('\n')[0]
        except Exception:
            pass
        
        return None
    
    def is_plex_running(self) -> bool:
        """Check if Plex is currently running."""
        for proc in psutil.process_iter(['pid', 'name', 'exe']):
            try:
                proc_info = proc.info
                if proc_info['name'] and 'plex' in proc_info['name'].lower():
                    return True
                if proc_info['exe'] and 'plex' in proc_info['exe'].lower():
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return False
    
    def activate_plex(self) -> Tuple[bool, str]:
        """
        Activate/Open Plex application.
        
        Returns:
            Tuple[bool, str]: (success, message)
        """
        try:
            # Check if Plex is already running
            if self.is_plex_running():
                self.logger.info("Plex is already running")
                # Try to bring it to foreground
                self._bring_plex_to_foreground()
                return True, "Plex is already running and brought to foreground"
            
            # Try to launch Plex executable
            if self.plex_executable:
                self.logger.info(f"Launching Plex from: {self.plex_executable}")
                subprocess.Popen([self.plex_executable], shell=True)
                time.sleep(3)  # Wait for application to start
                
                if self.is_plex_running():
                    return True, "Plex launched successfully"
                else:
                    self.logger.warning("Plex executable started but process not detected")
                    return True, "Plex launch attempted"
            
            # Fallback: Try to open Plex web interface
            if self.plex_server_url:
                self.logger.info("Opening Plex web interface as fallback")
                webbrowser.open(self.plex_server_url)
                return True, "Plex web interface opened in browser"
            
            # Final fallback: Try Windows Store app
            try:
                subprocess.run(['start', 'ms-windows-store://pdp/?productid=9WZDNCRFJ3Q8'], shell=True)
                return True, "Attempting to open Plex from Microsoft Store"
            except Exception:
                pass
            
            return False, "Could not find or launch Plex application"
            
        except Exception as e:
            self.logger.error(f"Error activating Plex: {e}")
            return False, f"Error launching Plex: {str(e)}"
    
    def _bring_plex_to_foreground(self) -> None:
        """Bring Plex window to foreground if running."""
        try:
            import ctypes
            from ctypes import wintypes
            
            def enum_windows_proc(hwnd, lParam):
                length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
                if length > 0:
                    buffer = ctypes.create_unicode_buffer(length + 1)
                    ctypes.windll.user32.GetWindowTextW(hwnd, buffer, length + 1)
                    window_title = buffer.value.lower()
                    
                    if 'plex' in window_title:
                        # Bring window to foreground
                        ctypes.windll.user32.ShowWindow(hwnd, 9)  # SW_RESTORE
                        ctypes.windll.user32.SetForegroundWindow(hwnd)
                        return False  # Stop enumeration
                return True
            
            WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
            ctypes.windll.user32.EnumWindows(WNDENUMPROC(enum_windows_proc), 0)
            
        except Exception as e:
            self.logger.debug(f"Could not bring Plex to foreground: {e}")
    
    def close_plex(self) -> Tuple[bool, str]:
        """
        Close Plex application.
        
        Returns:
            Tuple[bool, str]: (success, message)
        """
        try:
            plex_processes = []
            for proc in psutil.process_iter(['pid', 'name', 'exe']):
                try:
                    proc_info = proc.info
                    if (proc_info['name'] and 'plex' in proc_info['name'].lower()) or \
                       (proc_info['exe'] and 'plex' in proc_info['exe'].lower()):
                        plex_processes.append(proc)
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            if not plex_processes:
                return True, "Plex is not running"
            
            # Gracefully terminate Plex processes
            for proc in plex_processes:
                try:
                    proc.terminate()
                    proc.wait(timeout=5)
                except (psutil.NoSuchProcess, psutil.TimeoutExpired):
                    try:
                        proc.kill()  # Force kill if terminate doesn't work
                    except psutil.NoSuchProcess:
                        pass
            
            return True, f"Closed {len(plex_processes)} Plex process(es)"
            
        except Exception as e:
            self.logger.error(f"Error closing Plex: {e}")
            return False, f"Error closing Plex: {str(e)}"
    
    def send_plex_api_command(self, command: str, params: Dict = None) -> Tuple[bool, str]:
        """
        Send API command to Plex Media Server.
        
        Args:
            command: API command endpoint
            params: Additional parameters
            
        Returns:
            Tuple[bool, str]: (success, message)
        """
        if not self.plex_token:
            return False, "Plex token not configured"
        
        try:
            url = f"{self.plex_server_url}{command}"
            headers = {'X-Plex-Token': self.plex_token}
            
            if params:
                headers.update(params)
            
            response = requests.get(url, headers=headers, timeout=5)
            response.raise_for_status()
            
            return True, "Plex API command executed successfully"
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Plex API error: {e}")
            return False, f"Plex API error: {str(e)}"
        except Exception as e:
            self.logger.error(f"Error sending Plex command: {e}")
            return False, f"Error: {str(e)}"
    
    def search_plex_content(self, query: str) -> Tuple[bool, str]:
        """
        Search for content in Plex library.
        
        Args:
            query: Search query
            
        Returns:
            Tuple[bool, str]: (success, message)
        """
        if not self.plex_token:
            # Fallback: Open Plex with search in web interface
            search_url = f"{self.plex_server_url}/web/index.html#!/search?query={query.replace(' ', '%20')}"
            webbrowser.open(search_url)
            return True, f"Opened Plex search for: {query}"
        
        return self.send_plex_api_command(f"/search?query={query}")
    
    def control_playback(self, action: str) -> Tuple[bool, str]:
        """
        Control Plex playback.
        
        Args:
            action: Playback action (play, pause, stop, next, previous)
            
        Returns:
            Tuple[bool, str]: (success, message)
        """
        action_map = {
            'play': '/player/playback/play',
            'pause': '/player/playback/pause',
            'stop': '/player/playback/stop',
            'next': '/player/playback/skipNext',
            'previous': '/player/playback/skipPrevious'
        }
        
        if action not in action_map:
            return False, f"Unknown playback action: {action}"
        
        if not self.plex_token:
            # Fallback: Use keyboard shortcuts if Plex is running
            if self.is_plex_running():
                return self._send_keyboard_shortcut(action)
            else:
                return False, "Plex is not running and no API token configured"
        
        return self.send_plex_api_command(action_map[action])
    
    def _send_keyboard_shortcut(self, action: str) -> Tuple[bool, str]:
        """
        Send keyboard shortcuts to control Plex.
        
        Args:
            action: Action to perform
            
        Returns:
            Tuple[bool, str]: (success, message)
        """
        try:
            import pyautogui
            pyautogui.FAILSAFE = False
            
            # Bring Plex to foreground first
            self._bring_plex_to_foreground()
            time.sleep(0.5)
            
            # Map actions to keyboard shortcuts
            shortcuts = {
                'play': 'space',
                'pause': 'space',
                'next': 'right',
                'previous': 'left',
                'volume_up': 'up',
                'volume_down': 'down',
                'mute': 'm'
            }
            
            if action in shortcuts:
                pyautogui.press(shortcuts[action])
                return True, f"Sent {action} command to Plex"
            else:
                return False, f"No keyboard shortcut defined for {action}"
                
        except ImportError:
            return False, "PyAutoGUI not available for keyboard control"
        except Exception as e:
            self.logger.error(f"Error sending keyboard shortcut: {e}")
            return False, f"Error sending keyboard shortcut: {str(e)}"
    
    def get_plex_status(self) -> Tuple[bool, str]:
        """
        Get current Plex status.
        
        Returns:
            Tuple[bool, str]: (success, status_message)
        """
        try:
            status_parts = []
            
            # Check if Plex is running
            is_running = self.is_plex_running()
            status_parts.append(f"Plex is {'running' if is_running else 'not running'}")
            
            # Check server connectivity if token is available
            if self.plex_token:
                try:
                    response = requests.get(
                        f"{self.plex_server_url}/status/sessions",
                        headers={'X-Plex-Token': self.plex_token},
                        timeout=3
                    )
                    if response.status_code == 200:
                        status_parts.append("Server is accessible")
                    else:
                        status_parts.append("Server is not responding")
                except:
                    status_parts.append("Server is not accessible")
            
            # Check if executable is available
            if self.plex_executable:
                status_parts.append(f"Executable found at {os.path.basename(self.plex_executable)}")
            else:
                status_parts.append("No Plex executable found")
            
            return True, "; ".join(status_parts)
            
        except Exception as e:
            self.logger.error(f"Error getting Plex status: {e}")
            return False, f"Error getting status: {str(e)}"
    
    def process_voice_command(self, command: str, language: str = 'en-US') -> Tuple[bool, str]:
        """
        Process a voice command for Plex control.
        
        Args:
            command: Voice command text
            language: Language code
            
        Returns:
            Tuple[bool, str]: (success, response_message)
        """
        command_lower = command.lower()
        
        # Get commands for the specified language
        lang_commands = self.plex_commands.get(language, self.plex_commands['en-US'])
        
        # Check for activation commands
        for activate_cmd in lang_commands['activate']:
            if activate_cmd in command_lower:
                return self.activate_plex()
        
        # Check for close commands
        for close_cmd in lang_commands.get('close', []):
            if close_cmd in command_lower:
                return self.close_plex()
        
        # Check for playback control commands
        for action, commands in lang_commands.items():
            if action in ['play', 'pause', 'next', 'previous', 'volume_up', 'volume_down', 'mute']:
                for cmd in commands:
                    if cmd in command_lower:
                        if action in ['volume_up', 'volume_down', 'mute']:
                            return self._send_keyboard_shortcut(action)
                        else:
                            return self.control_playback(action)
        
        # Check for search commands
        for search_cmd in lang_commands.get('search', []):
            if search_cmd in command_lower:
                # Extract search query (everything after the search command)
                query = command_lower.split(search_cmd, 1)[1].strip()
                if query:
                    return self.search_plex_content(query)
                else:
                    return False, "No search query provided"
        
        return False, f"Unknown Plex command: {command}"
    
    def get_supported_commands(self, language: str = 'en-US') -> Dict[str, List[str]]:
        """
        Get supported voice commands for specified language.
        
        Args:
            language: Language code
            
        Returns:
            Dict[str, List[str]]: Dictionary of command categories and their phrases
        """
        return self.plex_commands.get(language, self.plex_commands['en-US'])


# Test the Plex integration
if __name__ == "__main__":
    import yaml
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    # Test configuration
    test_config = {
        'plex': {
            'server_url': 'http://localhost:32400',
            'token': '',  # Add your Plex token for full API functionality
            'client_name': 'AI Voice Assistant Test'
        }
    }
    
    # Create Plex controller
    plex = PlexController(test_config)
    
    print("🎬 Plex Integration Test")
    print("=" * 40)
    
    # Test status
    success, status = plex.get_plex_status()
    print(f"📊 Status: {status}")
    
    # Test supported commands
    print("\\n🎤 Supported Commands (English):")
    commands = plex.get_supported_commands('en-US')
    for category, cmd_list in commands.items():
        print(f"  {category.title()}: {', '.join(cmd_list[:3])}")
    
    # Test Hindi commands
    print("\\n🎤 Supported Commands (Hindi):")
    hindi_commands = plex.get_supported_commands('hi-IN')
    for category, cmd_list in hindi_commands.items():
        print(f"  {category.title()}: {', '.join(cmd_list[:2])}")
    
    # Interactive test
    print("\\n🧪 Interactive Test Mode")
    print("Try commands like:")
    print("  - 'open plex' or 'plex kholo'")
    print("  - 'play' or 'chalao'")
    print("  - 'search avengers'")
    print("  - 'close plex'")
    print("Type 'quit' to exit\\n")
    
    while True:
        try:
            user_input = input("Voice Command: ").strip()
            if user_input.lower() in ['quit', 'exit', 'q']:
                break
            
            if user_input:
                # Test with English first, then Hindi if not found
                success, message = plex.process_voice_command(user_input, 'en-US')
                if not success and any(ord(char) > 127 for char in user_input):
                    # Try Hindi if command contains non-ASCII characters
                    success, message = plex.process_voice_command(user_input, 'hi-IN')
                
                print(f"{'✅' if success else '❌'} {message}")
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print("\\n👋 Plex integration test completed!")
