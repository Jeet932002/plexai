"""
Voice Recognition Module
Handles speech-to-text functionality using the SpeechRecognition library.
"""

import speech_recognition as sr
import logging
import time
from typing import Optional, Dict, Any

class VoiceRecognizer:
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Voice Recognizer.
        
        Args:
            config: Configuration dictionary containing voice recognition settings
        """
        self.config = config.get('voice_recognition', {})
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone(
            device_index=self.config.get('microphone_index')
        )
        self.logger = logging.getLogger(__name__)
        
        # Configure recognizer settings
        self.recognizer.energy_threshold = self.config.get('energy_threshold', 300)
        self.recognizer.dynamic_energy_threshold = self.config.get('dynamic_energy_threshold', True)
        self.recognizer.pause_threshold = self.config.get('pause_threshold', 0.8)
        self.recognizer.operation_timeout = self.config.get('operation_timeout')
        self.recognizer.phrase_timeout = self.config.get('phrase_timeout')
        self.recognizer.non_speaking_duration = self.config.get('non_speaking_duration', 0.5)
        
        self.logger.info("Voice Recognizer initialized")
    
    def calibrate_microphone(self) -> None:
        """Calibrate the microphone for ambient noise."""
        try:
            with self.microphone as source:
                self.logger.info("Calibrating microphone for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=2)
                self.logger.info("Microphone calibrated successfully")
        except Exception as e:
            self.logger.error(f"Failed to calibrate microphone: {e}")
    
    def listen_for_wake_word(self, wake_word: str = "hey assistant") -> bool:
        """
        Listen for the wake word to activate the assistant.
        
        Args:
            wake_word: The wake word to listen for
            
        Returns:
            bool: True if wake word detected, False otherwise
        """
        try:
            with self.microphone as source:
                self.logger.debug("Listening for wake word...")
                audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=3)
            
            try:
                text = self.recognizer.recognize_google(audio).lower()
                self.logger.debug(f"Heard: {text}")
                
                if wake_word.lower() in text:
                    self.logger.info(f"Wake word '{wake_word}' detected!")
                    return True
                    
            except sr.UnknownValueError:
                pass  # No speech detected
            except sr.RequestError as e:
                self.logger.error(f"Recognition service error: {e}")
                
        except sr.WaitTimeoutError:
            pass  # Timeout, continue listening
        except Exception as e:
            self.logger.error(f"Error listening for wake word: {e}")
            
        return False
    
    def listen_for_command(self, timeout: int = 10) -> Optional[str]:
        """
        Listen for a voice command after wake word detection.
        
        Args:
            timeout: Maximum time to wait for command
            
        Returns:
            Optional[str]: The recognized command text or None if failed
        """
        try:
            self.logger.info("Listening for command...")
            with self.microphone as source:
                # Listen for command with timeout
                audio = self.recognizer.listen(
                    source, 
                    timeout=timeout, 
                    phrase_time_limit=10
                )
            
            # Recognize speech using Google Speech Recognition
            try:
                command = self.recognizer.recognize_google(audio)
                self.logger.info(f"Command recognized: {command}")
                return command
                
            except sr.UnknownValueError:
                self.logger.warning("Could not understand the command")
                return None
                
            except sr.RequestError as e:
                self.logger.error(f"Recognition service error: {e}")
                return None
                
        except sr.WaitTimeoutError:
            self.logger.warning("No command heard within timeout period")
            return None
            
        except Exception as e:
            self.logger.error(f"Error listening for command: {e}")
            return None
    
    def continuous_listen(self, wake_word: str = "hey assistant", callback=None) -> None:
        """
        Continuously listen for wake word and commands.
        
        Args:
            wake_word: The wake word to listen for
            callback: Function to call when command is recognized
        """
        self.logger.info("Starting continuous listening mode...")
        self.calibrate_microphone()
        
        while True:
            try:
                # Listen for wake word
                if self.listen_for_wake_word(wake_word):
                    # Wake word detected, listen for command
                    command = self.listen_for_command()
                    
                    if command and callback:
                        callback(command)
                    elif command:
                        self.logger.info(f"Command received: {command}")
                
                # Small delay to prevent excessive CPU usage
                time.sleep(0.1)
                
            except KeyboardInterrupt:
                self.logger.info("Stopping continuous listening...")
                break
            except Exception as e:
                self.logger.error(f"Error in continuous listening: {e}")
                time.sleep(1)  # Wait before retrying
    
    def test_microphone(self) -> bool:
        """
        Test if the microphone is working properly.
        
        Returns:
            bool: True if microphone is working, False otherwise
        """
        try:
            with self.microphone as source:
                self.logger.info("Testing microphone... Please speak something.")
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=3)
            
            text = self.recognizer.recognize_google(audio)
            self.logger.info(f"Microphone test successful. Heard: {text}")
            return True
            
        except sr.WaitTimeoutError:
            self.logger.error("Microphone test failed: No speech detected")
            return False
        except sr.UnknownValueError:
            self.logger.error("Microphone test failed: Could not understand speech")
            return False
        except Exception as e:
            self.logger.error(f"Microphone test failed: {e}")
            return False


if __name__ == "__main__":
    # Test the voice recognition module
    import yaml
    
    # Load configuration
    try:
        with open('../../config/config.yaml', 'r') as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        config = {
            'voice_recognition': {
                'energy_threshold': 300,
                'dynamic_energy_threshold': True,
                'pause_threshold': 0.8
            }
        }
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    # Test voice recognition
    recognizer = VoiceRecognizer(config)
    
    print("Testing microphone...")
    if recognizer.test_microphone():
        print("Microphone test passed!")
    else:
        print("Microphone test failed!")
