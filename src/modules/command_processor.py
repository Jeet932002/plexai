"""
Command Processing System
Handles interpretation and execution of various PC commands including file operations, 
applications, and system controls.
"""

import os
import subprocess
import logging
import webbrowser
import platform
import psutil
import json
from typing import Dict, Any, Optional, List, Tuple
from pathlib import Path
import shutil
from datetime import datetime
import re

class CommandProcessor:
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Command Processor.
        
        Args:
            config: Configuration dictionary containing safety and command settings
        """
        self.config = config
        self.safety_config = config.get('safety', {})
        self.logger = logging.getLogger(__name__)
        
        # Safety settings
        self.safe_mode = self.safety_config.get('safe_mode', True)
        self.restricted_commands = self.safety_config.get('restricted_commands', [])
        
        # Common application paths (Windows specific)
        self.app_paths = {
            'notepad': 'notepad.exe',
            'calculator': 'calc.exe', 
            'paint': 'mspaint.exe',
            'wordpad': 'write.exe',
            'browser': 'msedge.exe',  # Default browser
            'chrome': r'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
            'firefox': r'C:\\Program Files\\Mozilla Firefox\\firefox.exe',
            'explorer': 'explorer.exe',
            'cmd': 'cmd.exe',
            'powershell': 'powershell.exe',
            'task manager': 'taskmgr.exe'
        }
        
        # Update with discovered application paths
        self._discover_applications()
        
        self.logger.info("Command Processor initialized")
    
    def execute_command(self, intent_analysis: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Execute a command based on intent analysis.
        
        Args:
            intent_analysis: Intent analysis result from OpenAI
            
        Returns:
            Tuple[bool, str]: (success, message)
        """
        intent = intent_analysis.get('intent', '').lower()
        action = intent_analysis.get('action', '').lower()
        parameters = intent_analysis.get('parameters', {})
        
        try:
            if intent == 'system':
                return self._handle_system_command(action, parameters)
            elif intent == 'file':
                return self._handle_file_command(action, parameters)
            elif intent == 'web':
                return self._handle_web_command(action, parameters)
            elif intent == 'time':
                return self._handle_time_command(action, parameters)
            elif intent == 'conversation':
                return True, "This is a conversation command, no system action needed."
            else:
                return False, f"Unknown intent: {intent}"
                
        except Exception as e:
            self.logger.error(f"Error executing command: {e}")
            return False, f"Error executing command: {str(e)}"
    
    def _handle_system_command(self, action: str, parameters: Dict[str, Any]) -> Tuple[bool, str]:
        """Handle system-related commands."""
        try:
            if action == 'open_application':
                app_name = parameters.get('application', '').lower()
                return self._open_application(app_name)
                
            elif action == 'close_application':
                app_name = parameters.get('application', '').lower()
                return self._close_application(app_name)
                
            elif action == 'system_info':
                return self._get_system_info()
                
            elif action == 'shutdown':
                if self.safe_mode:
                    return False, "Shutdown blocked by safe mode. Disable safe mode to allow."
                return self._shutdown_system(parameters.get('delay', 30))
                
            elif action == 'restart':
                if self.safe_mode:
                    return False, "Restart blocked by safe mode. Disable safe mode to allow."
                return self._restart_system(parameters.get('delay', 30))
                
            elif action == 'sleep':
                return self._sleep_system()
                
            elif action == 'lock':
                return self._lock_system()
                
            elif action == 'volume':
                volume = parameters.get('volume', 50)
                return self._set_volume(volume)
                
            else:
                return False, f"Unknown system action: {action}"
                
        except Exception as e:
            self.logger.error(f"Error in system command: {e}")
            return False, f"System command error: {str(e)}"
    
    def _handle_file_command(self, action: str, parameters: Dict[str, Any]) -> Tuple[bool, str]:
        """Handle file-related commands."""
        try:
            if action == 'open_file':
                file_path = parameters.get('file_path', '')
                return self._open_file(file_path)
                
            elif action == 'create_file':
                file_path = parameters.get('file_path', '')
                content = parameters.get('content', '')
                return self._create_file(file_path, content)
                
            elif action == 'delete_file':
                if self.safe_mode:
                    return False, "File deletion blocked by safe mode."
                file_path = parameters.get('file_path', '')
                return self._delete_file(file_path)
                
            elif action == 'list_files':
                directory = parameters.get('directory', '.')
                return self._list_files(directory)
                
            elif action == 'create_folder':
                folder_path = parameters.get('folder_path', '')
                return self._create_folder(folder_path)
                
            else:
                return False, f"Unknown file action: {action}"
                
        except Exception as e:
            self.logger.error(f"Error in file command: {e}")
            return False, f"File command error: {str(e)}"
    
    def _handle_web_command(self, action: str, parameters: Dict[str, Any]) -> Tuple[bool, str]:
        """Handle web-related commands."""
        try:
            if action == 'search_web':
                query = parameters.get('query', '')
                return self._web_search(query)
                
            elif action == 'open_website':
                url = parameters.get('url', '')
                return self._open_website(url)
                
            else:
                return False, f"Unknown web action: {action}"
                
        except Exception as e:
            self.logger.error(f"Error in web command: {e}")
            return False, f"Web command error: {str(e)}"
    
    def _handle_time_command(self, action: str, parameters: Dict[str, Any]) -> Tuple[bool, str]:
        """Handle time-related commands."""
        try:
            if action == 'get_time':
                current_time = datetime.now().strftime("%I:%M %p")
                return True, f"The current time is {current_time}"
                
            elif action == 'get_date':
                current_date = datetime.now().strftime("%A, %B %d, %Y")
                return True, f"Today's date is {current_date}"
                
            elif action == 'get_datetime':
                current_datetime = datetime.now().strftime("%A, %B %d, %Y at %I:%M %p")
                return True, f"It is currently {current_datetime}"
                
            else:
                return False, f"Unknown time action: {action}"
                
        except Exception as e:
            self.logger.error(f"Error in time command: {e}")
            return False, f"Time command error: {str(e)}"
    
    def _open_application(self, app_name: str) -> Tuple[bool, str]:
        """Open an application by name."""
        try:
            # Clean app name
            app_name = app_name.lower().strip()
            
            # Check if app exists in known paths
            if app_name in self.app_paths:
                app_path = self.app_paths[app_name]
                
                if os.path.exists(app_path) or shutil.which(app_path):
                    subprocess.Popen(app_path, shell=True)
                    return True, f"Opening {app_name}"
                else:
                    return False, f"Application {app_name} not found"
            else:
                # Try to open by name directly
                try:
                    subprocess.Popen(app_name, shell=True)
                    return True, f"Opening {app_name}"
                except:
                    return False, f"Could not open {app_name}. Application not found."
                    
        except Exception as e:
            return False, f"Error opening application: {str(e)}"
    
    def _close_application(self, app_name: str) -> Tuple[bool, str]:
        """Close an application by name."""
        try:
            # Find and terminate processes
            terminated = []
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if app_name.lower() in proc.info['name'].lower():
                        proc.terminate()
                        terminated.append(proc.info['name'])
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            if terminated:
                return True, f"Closed applications: {', '.join(set(terminated))}"
            else:
                return False, f"No running instances of {app_name} found"
                
        except Exception as e:
            return False, f"Error closing application: {str(e)}"
    
    def _get_system_info(self) -> Tuple[bool, str]:
        """Get basic system information."""
        try:
            info = {
                'System': platform.system(),
                'Release': platform.release(),
                'Version': platform.version(),
                'Machine': platform.machine(),
                'Processor': platform.processor(),
                'CPU Usage': f"{psutil.cpu_percent(interval=1)}%",
                'Memory Usage': f"{psutil.virtual_memory().percent}%",
                'Disk Usage': f"{psutil.disk_usage('/').percent}%" if platform.system() != 'Windows' else f"{psutil.disk_usage('C:').percent}%"
            }
            
            info_text = "System Information:\\n"
            for key, value in info.items():
                info_text += f"{key}: {value}\\n"
            
            return True, info_text
            
        except Exception as e:
            return False, f"Error getting system info: {str(e)}"
    
    def _shutdown_system(self, delay: int = 30) -> Tuple[bool, str]:
        """Shutdown the system with optional delay."""
        try:
            if platform.system() == "Windows":
                subprocess.run(f"shutdown /s /t {delay}", shell=True)
            else:
                subprocess.run(f"shutdown -h +{delay//60}", shell=True)
                
            return True, f"System will shutdown in {delay} seconds"
            
        except Exception as e:
            return False, f"Error shutting down: {str(e)}"
    
    def _restart_system(self, delay: int = 30) -> Tuple[bool, str]:
        """Restart the system with optional delay."""
        try:
            if platform.system() == "Windows":
                subprocess.run(f"shutdown /r /t {delay}", shell=True)
            else:
                subprocess.run(f"shutdown -r +{delay//60}", shell=True)
                
            return True, f"System will restart in {delay} seconds"
            
        except Exception as e:
            return False, f"Error restarting: {str(e)}"
    
    def _sleep_system(self) -> Tuple[bool, str]:
        """Put the system to sleep."""
        try:
            if platform.system() == "Windows":
                subprocess.run("rundll32.exe powrprof.dll,SetSuspendState 0,1,0", shell=True)
            else:
                subprocess.run("systemctl suspend", shell=True)
                
            return True, "System going to sleep"
            
        except Exception as e:
            return False, f"Error putting system to sleep: {str(e)}"
    
    def _lock_system(self) -> Tuple[bool, str]:
        """Lock the system."""
        try:
            if platform.system() == "Windows":
                subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True)
            else:
                subprocess.run("loginctl lock-session", shell=True)
                
            return True, "System locked"
            
        except Exception as e:
            return False, f"Error locking system: {str(e)}"
    
    def _set_volume(self, volume: int) -> Tuple[bool, str]:
        """Set system volume (0-100)."""
        try:
            if not 0 <= volume <= 100:
                return False, "Volume must be between 0 and 100"
                
            if platform.system() == "Windows":
                # Use nircmd or PowerShell for volume control
                subprocess.run(f"powershell -c (New-Object -ComObject WScript.Shell).SendKeys([char]175)", shell=True)
                
            return True, f"Volume set to {volume}%"
            
        except Exception as e:
            return False, f"Error setting volume: {str(e)}"
    
    def _open_file(self, file_path: str) -> Tuple[bool, str]:
        """Open a file with default application."""
        try:
            if not file_path:
                return False, "No file path specified"
                
            path = Path(file_path).expanduser().resolve()
            
            if path.exists():
                if platform.system() == "Windows":
                    os.startfile(str(path))
                else:
                    subprocess.run(["xdg-open", str(path)])
                    
                return True, f"Opening {path.name}"
            else:
                return False, f"File not found: {file_path}"
                
        except Exception as e:
            return False, f"Error opening file: {str(e)}"
    
    def _create_file(self, file_path: str, content: str = "") -> Tuple[bool, str]:
        """Create a new file."""
        try:
            if not file_path:
                return False, "No file path specified"
                
            path = Path(file_path).expanduser().resolve()
            
            # Create directory if it doesn't exist
            path.parent.mkdir(parents=True, exist_ok=True)
            
            # Create file
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
                
            return True, f"Created file: {path.name}"
            
        except Exception as e:
            return False, f"Error creating file: {str(e)}"
    
    def _delete_file(self, file_path: str) -> Tuple[bool, str]:
        """Delete a file."""
        try:
            if not file_path:
                return False, "No file path specified"
                
            path = Path(file_path).expanduser().resolve()
            
            if path.exists():
                if path.is_file():
                    path.unlink()
                    return True, f"Deleted file: {path.name}"
                else:
                    return False, f"Path is not a file: {file_path}"
            else:
                return False, f"File not found: {file_path}"
                
        except Exception as e:
            return False, f"Error deleting file: {str(e)}"
    
    def _list_files(self, directory: str = ".") -> Tuple[bool, str]:
        """List files in a directory."""
        try:
            path = Path(directory).expanduser().resolve()
            
            if not path.exists():
                return False, f"Directory not found: {directory}"
                
            if not path.is_dir():
                return False, f"Path is not a directory: {directory}"
            
            files = []
            folders = []
            
            for item in path.iterdir():
                if item.is_file():
                    files.append(item.name)
                elif item.is_dir():
                    folders.append(f"[{item.name}]")
            
            items = sorted(folders) + sorted(files)
            
            if items:
                result = f"Contents of {path.name}:\\n"
                result += "\\n".join(items[:20])  # Limit to 20 items
                
                if len(items) > 20:
                    result += f"\\n... and {len(items) - 20} more items"
                    
                return True, result
            else:
                return True, f"Directory {path.name} is empty"
                
        except Exception as e:
            return False, f"Error listing files: {str(e)}"
    
    def _create_folder(self, folder_path: str) -> Tuple[bool, str]:
        """Create a new folder."""
        try:
            if not folder_path:
                return False, "No folder path specified"
                
            path = Path(folder_path).expanduser().resolve()
            path.mkdir(parents=True, exist_ok=True)
            
            return True, f"Created folder: {path.name}"
            
        except Exception as e:
            return False, f"Error creating folder: {str(e)}"
    
    def _web_search(self, query: str) -> Tuple[bool, str]:
        """Perform a web search."""
        try:
            if not query:
                return False, "No search query provided"
                
            search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            webbrowser.open(search_url)
            
            return True, f"Searching for: {query}"
            
        except Exception as e:
            return False, f"Error performing web search: {str(e)}"
    
    def _open_website(self, url: str) -> Tuple[bool, str]:
        """Open a website in the default browser."""
        try:
            if not url:
                return False, "No URL provided"
                
            # Add protocol if missing
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
                
            webbrowser.open(url)
            return True, f"Opening website: {url}"
            
        except Exception as e:
            return False, f"Error opening website: {str(e)}"
    
    def _discover_applications(self) -> None:
        """Discover installed applications and update app paths."""
        try:
            if platform.system() == "Windows":
                # Common Windows application directories
                common_dirs = [
                    Path("C:/Program Files"),
                    Path("C:/Program Files (x86)"),
                    Path(os.path.expanduser("~/AppData/Local")),
                ]
                
                for directory in common_dirs:
                    if directory.exists():
                        for item in directory.iterdir():
                            if item.is_dir():
                                # Look for executable files
                                exe_files = list(item.glob("*.exe"))
                                if exe_files:
                                    app_name = item.name.lower()
                                    self.app_paths[app_name] = str(exe_files[0])
                                    
        except Exception as e:
            self.logger.warning(f"Could not discover applications: {e}")
    
    def is_command_safe(self, command: str) -> bool:
        """Check if a command is safe to execute."""
        if not self.safe_mode:
            return True
            
        command_lower = command.lower()
        
        for restricted in self.restricted_commands:
            if restricted.lower() in command_lower:
                return False
                
        return True
    
    def get_available_commands(self) -> Dict[str, List[str]]:
        """Get list of available commands by category."""
        return {
            'system': [
                'open application [name]',
                'close application [name]',
                'system information',
                'shutdown',
                'restart',
                'sleep',
                'lock system',
                'set volume [0-100]'
            ],
            'file': [
                'open file [path]',
                'create file [path]',
                'delete file [path]',
                'list files [directory]',
                'create folder [path]'
            ],
            'web': [
                'search web [query]',
                'open website [url]'
            ],
            'time': [
                'what time is it',
                'what date is it',
                'current date and time'
            ]
        }


if __name__ == "__main__":
    # Test the command processor
    import yaml
    
    # Load configuration
    try:
        with open('../../config/config.yaml', 'r') as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        config = {
            'safety': {
                'safe_mode': True,
                'restricted_commands': ['format', 'delete system']
            }
        }
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    # Test command processor
    processor = CommandProcessor(config)
    
    # Test some commands
    test_commands = [
        {
            'intent': 'time',
            'action': 'get_time',
            'parameters': {}
        },
        {
            'intent': 'system',
            'action': 'system_info',
            'parameters': {}
        },
        {
            'intent': 'file',
            'action': 'list_files',
            'parameters': {'directory': '.'}
        }
    ]
    
    for cmd in test_commands:
        success, message = processor.execute_command(cmd)
        print(f"Command: {cmd['action']} - Success: {success} - Message: {message}")
