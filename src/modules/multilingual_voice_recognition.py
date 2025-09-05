"""
Multi-Language Voice Recognition Module
Handles speech-to-text functionality for Indian languages and English (USA).
"""

import speech_recognition as sr
import logging
import time
from typing import Optional, Dict, Any, List, Tuple
import langdetect

# Try to import googletrans, but handle gracefully if it fails
try:
    from googletrans import Translator
    GOOGLETRANS_AVAILABLE = True
except ImportError as e:
    logging.warning(f"googletrans not available: {e}. Translation features will be limited.")
    GOOGLETRANS_AVAILABLE = False
    Translator = None

class MultilingualVoiceRecognizer:
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Multi-Language Voice Recognizer.
        
        Args:
            config: Configuration dictionary containing voice recognition settings
        """
        self.config = config.get('multilingual_voice_recognition', {})
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone(
            device_index=self.config.get('microphone_index')
        )
        self.logger = logging.getLogger(__name__)
        
        # Initialize translator if available
        if GOOGLETRANS_AVAILABLE and Translator:
            try:
                self.translator = Translator()
                self.logger.info("Google Translate initialized successfully")
            except Exception as e:
                self.logger.warning(f"Failed to initialize Google Translate: {e}")
                self.translator = None
        else:
            self.translator = None
            self.logger.info("Running without Google Translate - using native text only")
        
        # Configure recognizer settings
        self.recognizer.energy_threshold = self.config.get('energy_threshold', 300)
        self.recognizer.dynamic_energy_threshold = self.config.get('dynamic_energy_threshold', True)
        self.recognizer.pause_threshold = self.config.get('pause_threshold', 0.8)
        self.recognizer.operation_timeout = self.config.get('operation_timeout')
        self.recognizer.phrase_timeout = self.config.get('phrase_timeout')
        self.recognizer.non_speaking_duration = self.config.get('non_speaking_duration', 0.5)
        
        # Language settings
        self.current_language = self.config.get('default_language', 'en-US')
        self.auto_detect_language = self.config.get('auto_detect_language', True)
        self.fallback_language = 'en-US'
        
        # Supported languages with Google Speech Recognition codes
        self.supported_languages = {
            # English variants
            'en-US': 'English (United States)',
            'en-IN': 'English (India)',
            
            # Indian languages
            'hi-IN': 'Hindi (India)',
            'bn-IN': 'Bengali (India)',
            'te-IN': 'Telugu (India)',
            'mr-IN': 'Marathi (India)',
            'ta-IN': 'Tamil (India)',
            'gu-IN': 'Gujarati (India)',
            'kn-IN': 'Kannada (India)',
            'ml-IN': 'Malayalam (India)',
            'pa-IN': 'Punjabi (India)',
            'or-IN': 'Odia (India)',
            'as-IN': 'Assamese (India)',
            'ur-IN': 'Urdu (India)',
            'ne-IN': 'Nepali (India)',
            'si-LK': 'Sinhala (Sri Lanka)',  # Related to Indian subcontinent
            
            # Additional regional variants
            'bn-BD': 'Bengali (Bangladesh)',
            'ur-PK': 'Urdu (Pakistan)',
        }
        
        # Language to ISO code mapping for translation
        self.language_iso_codes = {
            'en-US': 'en', 'en-IN': 'en',
            'hi-IN': 'hi', 'bn-IN': 'bn', 'te-IN': 'te',
            'mr-IN': 'mr', 'ta-IN': 'ta', 'gu-IN': 'gu',
            'kn-IN': 'kn', 'ml-IN': 'ml', 'pa-IN': 'pa',
            'or-IN': 'or', 'as-IN': 'as', 'ur-IN': 'ur',
            'ne-IN': 'ne', 'si-LK': 'si', 'bn-BD': 'bn', 'ur-PK': 'ur'
        }
        
        # Common wake words in different languages - using "plex" as primary wake word
        self.wake_words = {
            'en-US': ['plex', 'hey plex', 'hello plex'],
            'en-IN': ['plex', 'hey plex', 'hello plex'],
            'hi-IN': ['प्लेक्स', 'अरे प्लेक्स', 'हैलो प्लेक्स', 'plex', 'arre plex', 'hello plex'],
            'bn-IN': ['প্লেক্স', 'হে প্লেক্স', 'হ্যালো প্লেক্স', 'plex', 'he plex', 'hello plex'],
            'te-IN': ['ప్లెక్స్', 'హే ప్లెక్స్', 'హలో ప్లెక్స్', 'plex', 'he plex', 'hello plex'],
            'mr-IN': ['प्लेक्स', 'हे प्लेक्स', 'हॅलो प्लेक्स', 'plex', 'he plex', 'hello plex'],
            'ta-IN': ['ப்ளெக்ஸ்', 'ஹே ப்ளெக்ஸ்', 'ஹலோ ப்ளெக்ஸ்', 'plex', 'he plex', 'hello plex'],
            'gu-IN': ['પ્લેક્સ', 'હે પ્લેક્સ', 'હેલો પ્લેક્સ', 'plex', 'he plex', 'hello plex'],
            'kn-IN': ['ಪ್ಲೆಕ್ಸ್', 'ಹೇ ಪ್ಲೆಕ್ಸ್', 'ಹಲೋ ಪ್ಲೆಕ್ಸ್', 'plex', 'he plex', 'hello plex'],
            'ml-IN': ['പ്ലെക്സ്', 'ഹേ പ്ലെക്സ്', 'ഹലോ പ്ലെക്സ്', 'plex', 'he plex', 'hello plex'],
            'pa-IN': ['ਪਲੈਕਸ', 'ਹੇ ਪਲੈਕਸ', 'ਹੈਲੋ ਪਲੈਕਸ', 'plex', 'he plex', 'hello plex'],
            'or-IN': ['ପ୍ଲେକ୍ସ', 'ହେ ପ୍ଲେକ୍ସ', 'ହେଲୋ ପ୍ଲେକ୍ସ', 'plex', 'he plex', 'hello plex'],
            'as-IN': ['প্লেক্স', 'হে প্লেক্স', 'হেলো প্লেক্স', 'plex', 'he plex', 'hello plex'],
            'ur-IN': ['پلیکس', 'ارے پلیکس', 'ہیلو پلیکس', 'plex', 'are plex', 'hello plex'],
        }
        
        self.logger.info(f"Multi-Language Voice Recognizer initialized with {len(self.supported_languages)} languages")
    
    def get_supported_languages(self) -> Dict[str, str]:
        """Get list of supported languages."""
        return self.supported_languages.copy()
    
    def set_language(self, language_code: str) -> bool:
        """
        Set the current language for recognition.
        
        Args:
            language_code: Language code (e.g., 'hi-IN', 'en-US')
            
        Returns:
            bool: True if language was set successfully
        """
        if language_code in self.supported_languages:
            self.current_language = language_code
            self.logger.info(f"Language set to: {self.supported_languages[language_code]}")
            return True
        else:
            self.logger.error(f"Unsupported language code: {language_code}")
            return False
    
    def detect_language_from_text(self, text: str) -> str:
        """
        Detect language from text and map to supported language code.
        
        Args:
            text: Text to analyze
            
        Returns:
            str: Detected language code or fallback language
        """
        try:
            detected = langdetect.detect(text)
            
            # Map detected language to our supported codes
            language_mapping = {
                'en': 'en-US',
                'hi': 'hi-IN',
                'bn': 'bn-IN',
                'te': 'te-IN',
                'mr': 'mr-IN',
                'ta': 'ta-IN',
                'gu': 'gu-IN',
                'kn': 'kn-IN',
                'ml': 'ml-IN',
                'pa': 'pa-IN',
                'or': 'or-IN',
                'as': 'as-IN',
                'ur': 'ur-IN',
                'ne': 'ne-IN',
                'si': 'si-LK'
            }
            
            mapped_language = language_mapping.get(detected, self.fallback_language)
            self.logger.debug(f"Detected language: {detected} -> {mapped_language}")
            return mapped_language
            
        except Exception as e:
            self.logger.error(f"Language detection failed: {e}")
            return self.fallback_language
    
    def calibrate_microphone(self) -> None:
        """Calibrate the microphone for ambient noise."""
        try:
            with self.microphone as source:
                self.logger.info("Calibrating microphone for ambient noise...")
                self.recognizer.adjust_for_ambient_noise(source, duration=2)
                self.logger.info("Microphone calibrated successfully")
        except Exception as e:
            self.logger.error(f"Failed to calibrate microphone: {e}")
    
    def listen_for_wake_word_multilingual(self, custom_wake_words: List[str] = None) -> Tuple[bool, str]:
        """
        Listen for wake words in multiple languages.
        
        Args:
            custom_wake_words: Optional custom wake words to listen for
            
        Returns:
            Tuple[bool, str]: (detected, language_detected)
        """
        try:
            with self.microphone as source:
                self.logger.debug("Listening for multilingual wake words...")
                audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=3)
            
            # Try recognition with multiple languages
            recognized_text = None
            detected_language = self.fallback_language
            
            # First try current language
            try:
                recognized_text = self.recognizer.recognize_google(audio, language=self.current_language).lower()
                detected_language = self.current_language
            except (sr.UnknownValueError, sr.RequestError):
                pass
            
            # If current language fails, try other languages
            if not recognized_text:
                for lang_code in ['hi-IN', 'en-US', 'bn-IN', 'te-IN', 'ta-IN']:
                    if lang_code == self.current_language:
                        continue
                    try:
                        recognized_text = self.recognizer.recognize_google(audio, language=lang_code).lower()
                        detected_language = lang_code
                        break
                    except (sr.UnknownValueError, sr.RequestError):
                        continue
            
            if recognized_text:
                self.logger.debug(f"Heard in {detected_language}: {recognized_text}")
                
                # Check for wake words
                wake_words_to_check = custom_wake_words or []
                if detected_language in self.wake_words:
                    wake_words_to_check.extend(self.wake_words[detected_language])
                
                for wake_word in wake_words_to_check:
                    if wake_word.lower() in recognized_text:
                        self.logger.info(f"Wake word '{wake_word}' detected in {self.supported_languages[detected_language]}!")
                        if self.auto_detect_language and detected_language != self.current_language:
                            self.set_language(detected_language)
                        return True, detected_language
            
        except sr.WaitTimeoutError:
            pass  # Timeout, continue listening
        except Exception as e:
            self.logger.error(f"Error listening for wake word: {e}")
        
        return False, self.current_language
    
    def listen_for_command_multilingual(self, timeout: int = 10) -> Optional[Tuple[str, str]]:
        """
        Listen for a voice command in multiple languages.
        
        Args:
            timeout: Maximum time to wait for command
            
        Returns:
            Optional[Tuple[str, str]]: (command_text, language_code) or None if failed
        """
        try:
            self.logger.info(f"Listening for command in {self.supported_languages[self.current_language]}...")
            with self.microphone as source:
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=10
                )
            
            # Try recognition with current language first
            try:
                command = self.recognizer.recognize_google(audio, language=self.current_language)
                self.logger.info(f"Command recognized in {self.supported_languages[self.current_language]}: {command}")
                return command, self.current_language
            except sr.UnknownValueError:
                self.logger.debug(f"No speech understood in {self.current_language}")
            except sr.RequestError as e:
                self.logger.error(f"Recognition service error for {self.current_language}: {e}")
            
            # If current language fails, try auto-detection with fallback languages
            fallback_languages = ['en-US', 'hi-IN', 'en-IN']
            for lang_code in fallback_languages:
                if lang_code == self.current_language:
                    continue
                try:
                    command = self.recognizer.recognize_google(audio, language=lang_code)
                    self.logger.info(f"Command recognized in {self.supported_languages[lang_code]}: {command}")
                    
                    # Auto-switch language if enabled
                    if self.auto_detect_language:
                        detected_lang = self.detect_language_from_text(command)
                        if detected_lang in self.supported_languages:
                            self.set_language(detected_lang)
                            return command, detected_lang
                    
                    return command, lang_code
                except (sr.UnknownValueError, sr.RequestError):
                    continue
            
            self.logger.warning("Could not understand the command in any supported language")
            return None
            
        except sr.WaitTimeoutError:
            self.logger.warning("No command heard within timeout period")
            return None
        except Exception as e:
            self.logger.error(f"Error listening for command: {e}")
            return None
    
    def translate_text(self, text: str, target_language: str) -> str:
        """
        Translate text to target language.
        
        Args:
            text: Text to translate
            target_language: Target language code
            
        Returns:
            str: Translated text
        """
        try:
            if target_language in self.language_iso_codes:
                target_iso = self.language_iso_codes[target_language]
                result = self.translator.translate(text, dest=target_iso)
                return result.text
            else:
                return text
        except Exception as e:
            self.logger.error(f"Translation failed: {e}")
            return text
    
    def continuous_listen_multilingual(self, callback=None) -> None:
        """
        Continuously listen for wake words and commands in multiple languages.
        
        Args:
            callback: Function to call when command is recognized
        """
        self.logger.info("Starting multilingual continuous listening mode...")
        self.calibrate_microphone()
        
        while True:
            try:
                # Listen for wake word in any supported language
                wake_detected, detected_language = self.listen_for_wake_word_multilingual()
                
                if wake_detected:
                    # Wake word detected, listen for command
                    result = self.listen_for_command_multilingual()
                    
                    if result:
                        command, command_language = result
                        if callback:
                            callback(command, command_language)
                        else:
                            self.logger.info(f"Command received in {self.supported_languages[command_language]}: {command}")
                
                # Small delay to prevent excessive CPU usage
                time.sleep(0.1)
                
            except KeyboardInterrupt:
                self.logger.info("Stopping multilingual continuous listening...")
                break
            except Exception as e:
                self.logger.error(f"Error in multilingual continuous listening: {e}")
                time.sleep(1)  # Wait before retrying
    
    def test_microphone_multilingual(self) -> bool:
        """
        Test microphone with multiple languages.
        
        Returns:
            bool: True if microphone works with any supported language
        """
        test_languages = [self.current_language, 'en-US', 'hi-IN']
        
        for lang_code in test_languages:
            try:
                with self.microphone as source:
                    self.logger.info(f"Testing microphone with {self.supported_languages[lang_code]}... Please speak something.")
                    audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=3)
                
                text = self.recognizer.recognize_google(audio, language=lang_code)
                self.logger.info(f"Microphone test successful in {self.supported_languages[lang_code]}. Heard: {text}")
                return True
                
            except sr.WaitTimeoutError:
                self.logger.debug(f"No speech detected in {lang_code}")
                continue
            except sr.UnknownValueError:
                self.logger.debug(f"Could not understand speech in {lang_code}")
                continue
            except Exception as e:
                self.logger.debug(f"Microphone test failed for {lang_code}: {e}")
                continue
        
        self.logger.error("Microphone test failed for all tested languages")
        return False
    
    def get_current_language(self) -> str:
        """Get current language code."""
        return self.current_language
    
    def get_current_language_name(self) -> str:
        """Get current language name."""
        return self.supported_languages.get(self.current_language, "Unknown")


if __name__ == "__main__":
    # Test the multilingual voice recognition module
    import yaml
    
    # Load configuration
    try:
        with open('../../config/config.yaml', 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        config = {
            'multilingual_voice_recognition': {
                'energy_threshold': 300,
                'dynamic_energy_threshold': True,
                'pause_threshold': 0.8,
                'default_language': 'en-US',
                'auto_detect_language': True
            }
        }
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    # Test multilingual voice recognition
    recognizer = MultilingualVoiceRecognizer(config)
    
    print("Supported languages:")
    for code, name in recognizer.get_supported_languages().items():
        print(f"  {code}: {name}")
    
    print(f"\nCurrent language: {recognizer.get_current_language_name()}")
    
    print("\nTesting microphone with multilingual support...")
    if recognizer.test_microphone_multilingual():
        print("Multilingual microphone test passed!")
    else:
        print("Multilingual microphone test failed!")
    
    print("\nStarting multilingual listening mode...")
    print("Say wake words in any supported language:")
    for lang, words in recognizer.wake_words.items():
        if lang in ['en-US', 'hi-IN', 'bn-IN']:  # Show few examples
            print(f"  {recognizer.supported_languages[lang]}: {', '.join(words[:3])}")
    print("Press Ctrl+C to stop\n")
    
    def command_callback(command: str, language: str):
        print(f"\n✓ Command received in {recognizer.supported_languages[language]}: {command}")
        if language != 'en-US':
            translated = recognizer.translate_text(command, 'en-US')
            print(f"✓ English translation: {translated}")
        print("Listening for next command...\n")
    
    try:
        recognizer.continuous_listen_multilingual(callback=command_callback)
    except KeyboardInterrupt:
        print("\nMultilingual voice recognition test completed!")
