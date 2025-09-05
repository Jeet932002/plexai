"""
AI Voice Assistant Windows Service Wrapper
This module allows the AI Voice Assistant to run as a Windows service.
"""

import sys
import os
import servicemanager
import win32serviceutil
import win32service
import win32event
import logging
import time
from pathlib import Path

# Add the src directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from main import AIVoiceAssistant

class AIVoiceAssistantService(win32serviceutil.ServiceFramework):
    _svc_name_ = "AIVoiceAssistant"
    _svc_display_name_ = "AI Voice Assistant"
    _svc_description_ = "AI-powered voice assistant for Windows system control"

    def __init__(self, args):
        win32serviceutil.ServiceFramework.__init__(self, args)
        self.hWaitStop = win32event.CreateEvent(None, 0, 0, None)
        self.running = True
        self.assistant = None

    def SvcStop(self):
        """Stop the service"""
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        win32event.SetEvent(self.hWaitStop)
        self.running = False
        
        if self.assistant:
            try:
                self.assistant.shutdown()
            except Exception as e:
                servicemanager.LogErrorMsg(f"Error stopping assistant: {e}")
        
        servicemanager.LogMsg(servicemanager.EVENTLOG_INFORMATION_TYPE,
                             servicemanager.PYS_SERVICE_STOPPED,
                             (self._svc_name_, ''))

    def SvcDoRun(self):
        """Run the service"""
        servicemanager.LogMsg(servicemanager.EVENTLOG_INFORMATION_TYPE,
                             servicemanager.PYS_SERVICE_STARTED,
                             (self._svc_name_, ''))
        
        # Set up logging for the service
        self.setup_service_logging()
        
        try:
            # Change to the assistant directory
            script_dir = os.path.dirname(os.path.abspath(__file__))
            os.chdir(script_dir)
            
            # Initialize the assistant
            self.assistant = AIVoiceAssistant()
            
            servicemanager.LogInfoMsg("AI Voice Assistant service starting...")
            
            # Start the assistant in a separate thread-like manner
            self.run_assistant()
            
        except Exception as e:
            servicemanager.LogErrorMsg(f"Failed to start AI Voice Assistant service: {e}")
            self.SvcStop()

    def setup_service_logging(self):
        """Setup logging for service operation"""
        log_dir = Path(__file__).parent / 'logs'
        log_dir.mkdir(exist_ok=True)
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_dir / 'service.log'),
                logging.StreamHandler()
            ]
        )

    def run_assistant(self):
        """Run the assistant with service monitoring"""
        try:
            # Test components first
            if not self.assistant.test_components():
                servicemanager.LogWarningMsg("Some assistant components failed tests")
            
            # Start the assistant
            servicemanager.LogInfoMsg("Starting AI Voice Assistant...")
            
            # Run the assistant in a way that can be interrupted
            self.assistant.is_running = True
            
            while self.running:
                try:
                    # Check if we should stop
                    if win32event.WaitForSingleObject(self.hWaitStop, 1000) == win32event.WAIT_OBJECT_0:
                        break
                    
                    # Let the assistant process one loop iteration
                    if self.assistant.voice_recognizer:
                        if self.assistant.voice_recognizer.listen_for_wake_word(self.assistant.wake_word):
                            self.assistant._handle_wake_word_detected()
                    
                except Exception as e:
                    servicemanager.LogErrorMsg(f"Error in assistant loop: {e}")
                    time.sleep(5)  # Wait before retrying
            
        except Exception as e:
            servicemanager.LogErrorMsg(f"Critical error in assistant service: {e}")
        
        finally:
            servicemanager.LogInfoMsg("AI Voice Assistant service stopping...")

def main():
    """Main entry point for service management"""
    if len(sys.argv) == 1:
        # No arguments - try to start as service
        servicemanager.Initialize()
        servicemanager.PrepareToHostSingle(AIVoiceAssistantService)
        servicemanager.StartServiceCtrlDispatcher()
    else:
        # Handle service installation/removal
        win32serviceutil.HandleCommandLine(AIVoiceAssistantService)

if __name__ == '__main__':
    main()
