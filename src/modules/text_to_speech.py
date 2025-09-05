"""
Text-to-Speech Module
Handles text-to-speech functionality using pyttsx3 library.
"""

import pyttsx3
import logging
from typing import Optional, Dict, Any, List
import threading
import queue
import time

class TextToSpeechEngine:
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Text-to-Speech Engine.
        
        Args:
            config: Configuration dictionary containing TTS settings
        """
        self.config = config.get('text_to_speech', {})
        self.logger = logging.getLogger(__name__)
        
        # Initialize pyttsx3 engine
        try:
            self.engine = pyttsx3.init(
                driverName=self.config.get('engine', 'sapi5')
            )
        except Exception as e:
            self.logger.error(f"Failed to initialize TTS engine: {e}")
            raise
        
        # Configure voice properties
        self._configure_voice()
        
        # Speech queue for handling multiple requests
        self.speech_queue = queue.Queue()
        self.is_speaking = False
        self.speech_thread = None
        
        # Start speech processing thread
        self._start_speech_thread()
        
        self.logger.info("Text-to-Speech Engine initialized")
    
    def _configure_voice(self) -> None:
        """Configure voice properties like rate, volume, and voice selection."""
        try:
            # Set speech rate
            rate = self.config.get('rate', 200)
            self.engine.setProperty('rate', rate)
            
            # Set volume (0.0 to 1.0)
            volume = self.config.get('volume', 0.9)
            self.engine.setProperty('volume', volume)
            
            # Set voice (if specified)
            voices = self.engine.getProperty('voices')
            voice_index = self.config.get('voice_index', 0)
            
            if voices and len(voices) > voice_index:
                self.engine.setProperty('voice', voices[voice_index].id)
                self.logger.info(f"Voice set to: {voices[voice_index].name}")
            else:
                self.logger.warning("Specified voice index not available, using default")
                
        except Exception as e:
            self.logger.error(f"Error configuring voice: {e}")
    
    def get_available_voices(self) -> List[Dict[str, str]]:
        """
        Get list of available voices on the system.
        
        Returns:
            List of dictionaries containing voice information
        """
        voices = []
        try:
            system_voices = self.engine.getProperty('voices')
            for i, voice in enumerate(system_voices):
                voices.append({
                    'index': i,
                    'id': voice.id,
                    'name': voice.name,
                    'language': getattr(voice, 'languages', ['Unknown'])[0] if hasattr(voice, 'languages') else 'Unknown',
                    'gender': getattr(voice, 'gender', 'Unknown')
                })
        except Exception as e:
            self.logger.error(f"Error getting available voices: {e}")
        
        return voices
    
    def set_voice(self, voice_index: int) -> bool:
        """
        Set the voice by index.
        
        Args:
            voice_index: Index of the voice to use
            
        Returns:
            bool: True if voice was set successfully, False otherwise
        """
        try:
            voices = self.engine.getProperty('voices')
            if voices and len(voices) > voice_index:
                self.engine.setProperty('voice', voices[voice_index].id)
                self.logger.info(f"Voice changed to: {voices[voice_index].name}")
                return True
            else:
                self.logger.error(f"Voice index {voice_index} not available")
                return False
        except Exception as e:
            self.logger.error(f"Error setting voice: {e}")
            return False
    
    def set_rate(self, rate: int) -> bool:
        """
        Set the speech rate.
        
        Args:
            rate: Speech rate (words per minute)
            
        Returns:
            bool: True if rate was set successfully, False otherwise
        """
        try:
            self.engine.setProperty('rate', rate)
            self.config['rate'] = rate
            self.logger.info(f"Speech rate set to: {rate}")
            return True
        except Exception as e:
            self.logger.error(f"Error setting speech rate: {e}")
            return False
    
    def set_volume(self, volume: float) -> bool:
        """
        Set the speech volume.
        
        Args:
            volume: Volume level (0.0 to 1.0)
            
        Returns:
            bool: True if volume was set successfully, False otherwise
        """
        try:
            if 0.0 <= volume <= 1.0:
                self.engine.setProperty('volume', volume)
                self.config['volume'] = volume
                self.logger.info(f"Speech volume set to: {volume}")
                return True
            else:
                self.logger.error("Volume must be between 0.0 and 1.0")
                return False
        except Exception as e:
            self.logger.error(f"Error setting speech volume: {e}")
            return False
    
    def speak(self, text: str, priority: bool = False) -> bool:
        """
        Add text to speech queue.
        
        Args:
            text: Text to speak
            priority: If True, add to front of queue
            
        Returns:
            bool: True if text was queued successfully, False otherwise
        """
        try:
            if not text or not text.strip():
                return False
                
            # Clean text for better speech
            cleaned_text = self._clean_text_for_speech(text)
            
            if priority:
                # For priority messages, clear queue and speak immediately
                self._clear_queue()
                self.speech_queue.put(('priority', cleaned_text))
            else:
                self.speech_queue.put(('normal', cleaned_text))
            
            self.logger.debug(f"Text queued for speech: {cleaned_text[:50]}...")
            return True
            
        except Exception as e:
            self.logger.error(f"Error queuing text for speech: {e}")
            return False
    
    def speak_immediately(self, text: str) -> bool:
        """
        Speak text immediately, bypassing the queue.
        
        Args:
            text: Text to speak
            
        Returns:
            bool: True if speech was successful, False otherwise
        """
        try:
            if not text or not text.strip():
                return False
                
            # Stop current speech
            self.stop_speaking()
            
            # Clean and speak text
            cleaned_text = self._clean_text_for_speech(text)
            
            self.is_speaking = True
            self.engine.say(cleaned_text)
            self.engine.runAndWait()
            self.is_speaking = False
            
            self.logger.info(f"Spoke immediately: {cleaned_text[:50]}...")
            return True
            
        except Exception as e:
            self.logger.error(f"Error speaking immediately: {e}")
            self.is_speaking = False
            return False
    
    def stop_speaking(self) -> None:
        """Stop current speech and clear the queue."""
        try:
            self.engine.stop()
            self._clear_queue()
            self.is_speaking = False
            self.logger.info("Speech stopped")
        except Exception as e:
            self.logger.error(f"Error stopping speech: {e}")
    
    def is_busy(self) -> bool:
        """
        Check if the TTS engine is currently speaking.
        
        Returns:
            bool: True if speaking, False otherwise
        """
        return self.is_speaking or not self.speech_queue.empty()
    
    def wait_until_done(self, timeout: Optional[float] = None) -> bool:
        """
        Wait until all queued speech is complete.
        
        Args:
            timeout: Maximum time to wait in seconds
            
        Returns:
            bool: True if completed, False if timed out
        """
        start_time = time.time()
        
        while self.is_busy():
            if timeout and (time.time() - start_time) > timeout:
                return False
            time.sleep(0.1)
        
        return True
    
    def _clean_text_for_speech(self, text: str) -> str:
        """
        Clean and prepare text for better speech synthesis.
        
        Args:
            text: Raw text to clean
            
        Returns:
            str: Cleaned text
        """
        # Remove or replace problematic characters
        text = text.replace('\\n', '. ')
        text = text.replace('\\t', ' ')
        text = text.replace('  ', ' ')
        
        # Handle URLs
        text = text.replace('http://', 'h t t p ')
        text = text.replace('https://', 'h t t p s ')
        text = text.replace('www.', 'w w w dot ')
        
        # Handle common abbreviations
        text = text.replace('e.g.', 'for example')
        text = text.replace('i.e.', 'that is')
        text = text.replace('etc.', 'etcetera')
        
        # Limit length to prevent very long speech
        max_length = 500  # Adjust as needed
        if len(text) > max_length:
            text = text[:max_length] + "... message truncated."
        
        return text.strip()
    
    def _clear_queue(self) -> None:
        """Clear the speech queue."""
        while not self.speech_queue.empty():
            try:
                self.speech_queue.get_nowait()
            except queue.Empty:
                break
    
    def _start_speech_thread(self) -> None:
        """Start the background thread for processing speech queue."""
        def speech_worker():
            while True:
                try:
                    # Get next item from queue (blocks until available)
                    priority, text = self.speech_queue.get(timeout=1)
                    
                    if text is None:  # Shutdown signal
                        break
                    
                    # Speak the text
                    self.is_speaking = True
                    self.engine.say(text)
                    self.engine.runAndWait()
                    self.is_speaking = False
                    
                    # Mark task as done
                    self.speech_queue.task_done()
                    
                except queue.Empty:
                    continue
                except Exception as e:
                    self.logger.error(f"Error in speech worker: {e}")
                    self.is_speaking = False
        
        self.speech_thread = threading.Thread(target=speech_worker, daemon=True)
        self.speech_thread.start()
        self.logger.info("Speech processing thread started")
    
    def shutdown(self) -> None:
        """Shutdown the TTS engine and stop all speech."""
        try:
            # Stop current speech
            self.stop_speaking()
            
            # Signal speech thread to shutdown
            self.speech_queue.put((None, None))
            
            # Wait for thread to finish
            if self.speech_thread and self.speech_thread.is_alive():
                self.speech_thread.join(timeout=2)
            
            self.logger.info("TTS Engine shutdown complete")
            
        except Exception as e:
            self.logger.error(f"Error during TTS shutdown: {e}")
    
    def test_speech(self) -> bool:
        """
        Test the TTS engine with a simple phrase.
        
        Returns:
            bool: True if test successful, False otherwise
        """
        try:
            test_text = "Text to speech engine test successful."
            self.speak_immediately(test_text)
            self.logger.info("TTS test completed")
            return True
        except Exception as e:
            self.logger.error(f"TTS test failed: {e}")
            return False


if __name__ == "__main__":
    # Test the text-to-speech module
    import yaml
    
    # Load configuration
    try:
        with open('../../config/config.yaml', 'r') as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        config = {
            'text_to_speech': {
                'engine': 'sapi5',
                'rate': 200,
                'volume': 0.9,
                'voice_index': 0
            }
        }
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    # Test TTS
    try:
        tts = TextToSpeechEngine(config)
        
        print("Available voices:")
        voices = tts.get_available_voices()
        for voice in voices:
            print(f"  {voice['index']}: {voice['name']} ({voice['language']})")
        
        print("\\nTesting TTS engine...")
        if tts.test_speech():
            print("TTS test passed!")
        else:
            print("TTS test failed!")
            
        # Test queue functionality
        print("\\nTesting queue functionality...")
        tts.speak("This is the first message.")
        tts.speak("This is the second message.")
        tts.speak("This is the third message.")
        
        # Wait for all messages to complete
        tts.wait_until_done(timeout=10)
        
        print("Queue test completed!")
        
        # Shutdown
        tts.shutdown()
        
    except Exception as e:
        print(f"Test failed: {e}")
