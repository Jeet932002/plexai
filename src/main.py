"""
AI Voice Assistant - Main Application
Main entry point that integrates all modules to create a complete voice assistant.
"""

import os
import sys
import logging
import yaml
from dotenv import load_dotenv
from typing import Dict, Any
import colorlog
import signal
from pathlib import Path

# Add modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))

from modules.voice_recognition import VoiceRecognizer
from modules.openai_integration import OpenRouterAssistant
from modules.text_to_speech import TextToSpeechEngine
from modules.command_processor import CommandProcessor

class AIVoiceAssistant:
    def __init__(self, config_path: str = None):
        """
        Initialize the AI Voice Assistant.
        
        Args:
            config_path: Path to configuration file
        """
        # Load environment variables
        load_dotenv()
        
        # Load configuration
        self.config = self._load_config(config_path)
        
        # Setup logging
        self._setup_logging()
        self.logger = logging.getLogger(__name__)
        
        # Initialize components
        self.voice_recognizer = None
        self.openrouter_assistant = None
        self.tts_engine = None
        self.command_processor = None
        
        # Application state
        self.is_running = False
        self.wake_word = os.getenv('WAKE_WORD', 'hey assistant')
        
        # Initialize all components
        self._initialize_components()
        
        # Setup signal handlers for graceful shutdown
        self._setup_signal_handlers()
        
        self.logger.info("AI Voice Assistant initialized successfully")
    
    def _load_config(self, config_path: str = None) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        if not config_path:
            # Try to find config file relative to this script
            current_dir = Path(__file__).parent
            config_path = current_dir.parent / 'config' / 'config.yaml'
        
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
                return config
        except FileNotFoundError:
            print(f"Configuration file not found: {config_path}")
            print("Using default configuration...")
            return self._get_default_config()
        except Exception as e:
            print(f"Error loading configuration: {e}")
            print("Using default configuration...")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration if config file is not found."""
        return {
            'voice_recognition': {
                'energy_threshold': 300,
                'dynamic_energy_threshold': True,
                'pause_threshold': 0.8
            },
            'text_to_speech': {
                'engine': 'sapi5',
                'rate': 200,
                'volume': 0.9,
                'voice_index': 0
            },
            'openrouter': {
                'model': 'openai/gpt-3.5-turbo',
                'max_tokens': 150,
                'temperature': 0.7
            },
            'safety': {
                'safe_mode': True,
                'restricted_commands': ['format', 'delete system']
            },
            'logging': {
                'level': 'INFO',
                'file': 'logs/assistant.log'
            }
        }
    
    def _setup_logging(self) -> None:
        """Setup logging configuration."""
        logging_config = self.config.get('logging', {})
        log_level = logging_config.get('level', 'INFO').upper()
        log_file = logging_config.get('file', 'logs/assistant.log')
        
        # Create logs directory if it doesn't exist
        Path(log_file).parent.mkdir(parents=True, exist_ok=True)
        
        # Setup colored logging for console
        console_handler = colorlog.StreamHandler()
        console_handler.setFormatter(colorlog.ColoredFormatter(
            '%(log_color)s%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        ))
        
        # Setup file logging
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        ))
        
        # Configure root logger
        logger = logging.getLogger()
        logger.setLevel(getattr(logging, log_level))
        logger.addHandler(console_handler)
        logger.addHandler(file_handler)
        
        # Reduce logging from some noisy libraries
        logging.getLogger('requests').setLevel(logging.WARNING)
        logging.getLogger('urllib3').setLevel(logging.WARNING)
    
    def _initialize_components(self) -> None:
        """Initialize all assistant components."""
        try:
            # Initialize Text-to-Speech first (for error announcements)
            self.logger.info("Initializing Text-to-Speech engine...")
            self.tts_engine = TextToSpeechEngine(self.config)
            
            # Initialize Voice Recognition
            self.logger.info("Initializing Voice Recognition...")
            self.voice_recognizer = VoiceRecognizer(self.config)
            
            # Initialize Command Processor
            self.logger.info("Initializing Command Processor...")
            self.command_processor = CommandProcessor(self.config)
            
            # Initialize OpenRouter Assistant
            self.logger.info("Initializing OpenRouter Assistant...")
            self.openrouter_assistant = OpenRouterAssistant(self.config)
            
            # Test OpenRouter connection
            if not self.openrouter_assistant.test_connection():
                raise Exception("Failed to connect to OpenRouter API")
            
            # Set up advanced features
            self.logger.info("Setting up advanced features...")
            if hasattr(self.command_processor, 'set_openrouter_assistant'):
                self.command_processor.set_openrouter_assistant(self.openrouter_assistant)
            
            self.logger.info("All components initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize components: {e}")
            if self.tts_engine:
                self.tts_engine.speak_immediately(f"Initialization error: {str(e)}")
            raise
    
    def _setup_signal_handlers(self) -> None:
        """Setup signal handlers for graceful shutdown."""
        def signal_handler(signum, frame):
            self.logger.info(f"Received signal {signum}, shutting down...")
            self.shutdown()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    def start(self) -> None:
        """Start the voice assistant."""
        if self.is_running:
            self.logger.warning("Assistant is already running")
            return
        
        self.logger.info("Starting AI Voice Assistant...")
        self.tts_engine.speak("AI Voice Assistant starting up. Say the wake word to activate me.")
        
        # Test microphone
        if not self.voice_recognizer.test_microphone():
            error_msg = "Microphone test failed. Please check your microphone."
            self.logger.error(error_msg)
            self.tts_engine.speak_immediately(error_msg)
            return
        
        self.is_running = True
        
        # Start listening loop
        self.tts_engine.speak(f"Ready! Say '{self.wake_word}' to activate me.")
        self.logger.info(f"Listening for wake word: '{self.wake_word}'")
        
        try:
            self._main_loop()
        except KeyboardInterrupt:
            self.logger.info("Interrupted by user")
        except Exception as e:
            self.logger.error(f"Error in main loop: {e}")
            self.tts_engine.speak_immediately("An error occurred. Please check the logs.")
        finally:
            self.shutdown()
    
    def _main_loop(self) -> None:
        """Main listening and processing loop."""
        while self.is_running:
            try:
                # Listen for wake word
                if self.voice_recognizer.listen_for_wake_word(self.wake_word):
                    self._handle_wake_word_detected()
                    
            except Exception as e:
                self.logger.error(f"Error in main loop iteration: {e}")
                continue
    
    def _handle_wake_word_detected(self) -> None:
        """Handle wake word detection and process command."""
        try:
            # Acknowledge wake word
            self.tts_engine.speak("Yes? How can I help you?", priority=True)
            
            # Listen for command
            command = self.voice_recognizer.listen_for_command()
            
            if not command:
                self.tts_engine.speak("I didn't hear anything. Try again.")
                return
            
            self.logger.info(f"Processing command: {command}")
            
            # Process the command
            self._process_command(command)
            
        except Exception as e:
            self.logger.error(f"Error handling wake word: {e}")
            self.tts_engine.speak("Sorry, I encountered an error processing your request.")
    
    def _process_command(self, command: str) -> None:
        """Process a voice command."""
        try:
            # Analyze intent using OpenRouter
            intent_analysis = self.openrouter_assistant.analyze_intent(command)
            self.logger.info(f"Intent analysis: {intent_analysis}")
            
            # Check if this requires system action
            if intent_analysis.get('requires_system_action', False):
                success, result = self.command_processor.execute_command(intent_analysis)
                
                if success:
                    # Command executed successfully
                    response = f"Done. {result}"
                    self.logger.info(f"Command executed successfully: {result}")
                else:
                    # Command failed
                    response = f"I couldn't do that. {result}"
                    self.logger.warning(f"Command execution failed: {result}")
                
                # Speak the result
                self.tts_engine.speak(response)
            else:
                # This is a conversation command, get AI response
                response = self.openrouter_assistant.process_command(
                    command,
                    context={'timestamp': str(self._get_current_time())}
                )
                
                # Speak the AI response
                self.tts_engine.speak(response)
                self.logger.info(f"AI response: {response}")
                
        except Exception as e:
            error_msg = f"Error processing command: {e}"
            self.logger.error(error_msg)
            self.tts_engine.speak("I encountered an error processing your request.")
    
    def _get_current_time(self) -> str:
        """Get current time for context."""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def test_components(self) -> bool:
        """Test all components to ensure they're working."""
        self.logger.info("Testing all components...")
        
        tests_passed = 0
        total_tests = 4
        
        # Test TTS
        try:
            if self.tts_engine.test_speech():
                self.logger.info("✓ Text-to-Speech test passed")
                tests_passed += 1
            else:
                self.logger.error("✗ Text-to-Speech test failed")
        except Exception as e:
            self.logger.error(f"✗ Text-to-Speech test error: {e}")
        
        # Test Voice Recognition
        try:
            if self.voice_recognizer.test_microphone():
                self.logger.info("✓ Voice Recognition test passed")
                tests_passed += 1
            else:
                self.logger.error("✗ Voice Recognition test failed")
        except Exception as e:
            self.logger.error(f"✗ Voice Recognition test error: {e}")
        
        # Test OpenRouter
        try:
            if self.openrouter_assistant.test_connection():
                self.logger.info("✓ OpenRouter integration test passed")
                tests_passed += 1
            else:
                self.logger.error("✗ OpenRouter integration test failed")
        except Exception as e:
            self.logger.error(f"✗ OpenRouter integration test error: {e}")
        
        # Test Command Processor
        try:
            test_intent = {
                'intent': 'time',
                'action': 'get_time',
                'parameters': {}
            }
            success, _ = self.command_processor.execute_command(test_intent)
            if success:
                self.logger.info("✓ Command Processor test passed")
                tests_passed += 1
            else:
                self.logger.error("✗ Command Processor test failed")
        except Exception as e:
            self.logger.error(f"✗ Command Processor test error: {e}")
        
        success_rate = (tests_passed / total_tests) * 100
        self.logger.info(f"Component tests completed: {tests_passed}/{total_tests} passed ({success_rate:.1f}%)")
        
        return tests_passed == total_tests
    
    def shutdown(self) -> None:
        """Shutdown the voice assistant gracefully."""
        if not self.is_running:
            return
        
        self.logger.info("Shutting down AI Voice Assistant...")
        self.is_running = False
        
        try:
            if self.tts_engine:
                self.tts_engine.speak_immediately("Goodbye!")
                self.tts_engine.shutdown()
        except Exception as e:
            self.logger.error(f"Error shutting down TTS: {e}")
        
        self.logger.info("AI Voice Assistant shutdown complete")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current status of the assistant."""
        return {
            'running': self.is_running,
            'wake_word': self.wake_word,
            'components_initialized': all([
                self.voice_recognizer is not None,
                self.openrouter_assistant is not None,
                self.tts_engine is not None,
                self.command_processor is not None
            ]),
            'safe_mode': self.command_processor.safe_mode if self.command_processor else True
        }


def main():
    """Main entry point."""
    print("=" * 60)
    print("AI Voice Assistant")
    print("=" * 60)
    print()
    
    try:
        # Initialize assistant
        assistant = AIVoiceAssistant()
        
        # Test components
        print("Testing components...")
        if assistant.test_components():
            print("All components working correctly!")
        else:
            print("Some components have issues. Check logs for details.")
        
        print()
        print("Starting voice assistant...")
        print("Press Ctrl+C to stop")
        print()
        
        # Start the assistant
        assistant.start()
        
    except KeyboardInterrupt:
        print("\n\nGoodbye!")
    except Exception as e:
        print(f"\nFatal error: {e}")
        logging.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
