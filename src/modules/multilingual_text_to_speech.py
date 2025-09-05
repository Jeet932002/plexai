"""
Multi-Language Text-to-Speech Module
Handles text-to-speech functionality for Indian languages and English (USA).
"""

import pyttsx3
import logging
from typing import Optional, Dict, Any, List, Tuple
import threading
import queue
import time
import os
import requests
import json

# Try to import googletrans, but handle gracefully if it fails
try:
    from googletrans import Translator
    GOOGLETRANS_AVAILABLE = True
except ImportError as e:
    logging.warning(f"googletrans not available: {e}. Translation features will be limited.")
    GOOGLETRANS_AVAILABLE = False
    Translator = None

class MultilingualTextToSpeechEngine:
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the Multi-Language Text-to-Speech Engine.
        
        Args:
            config: Configuration dictionary containing TTS settings
        """
        self.config = config.get('multilingual_text_to_speech', {})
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
        
        # Initialize pyttsx3 engine for offline TTS
        try:
            self.engine = pyttsx3.init(
                driverName=self.config.get('engine', 'sapi5')
            )
        except Exception as e:
            self.logger.error(f"Failed to initialize TTS engine: {e}")
            raise
        
        # Current language settings
        self.current_language = self.config.get('default_language', 'en-US')
        self.auto_translate = self.config.get('auto_translate', True)
        self.fallback_language = 'en-US'
        
        # Supported languages with voice mappings
        self.supported_languages = {
            # English variants
            'en-US': {
                'name': 'English (United States)',
                'voice_names': ['Microsoft David Desktop', 'Microsoft Zira Desktop', 'Microsoft Mark Mobile'],
                'google_lang_code': 'en',
                'rate': 200,
                'volume': 0.9
            },
            'en-IN': {
                'name': 'English (India)',
                'voice_names': ['Microsoft Heera Desktop', 'Microsoft Ravi Desktop'],
                'google_lang_code': 'en',
                'rate': 180,
                'volume': 0.9
            },
            
            # Indian languages
            'hi-IN': {
                'name': 'Hindi (India)',
                'voice_names': ['Microsoft Hemant Desktop', 'Microsoft Kalpana Desktop'],
                'google_lang_code': 'hi',
                'rate': 160,
                'volume': 0.9
            },
            'bn-IN': {
                'name': 'Bengali (India)',
                'voice_names': ['Microsoft Tamal Desktop'],
                'google_lang_code': 'bn',
                'rate': 150,
                'volume': 0.9
            },
            'te-IN': {
                'name': 'Telugu (India)',
                'voice_names': ['Microsoft Heera Desktop'],
                'google_lang_code': 'te',
                'rate': 160,
                'volume': 0.9
            },
            'mr-IN': {
                'name': 'Marathi (India)',
                'voice_names': ['Microsoft Hemant Desktop'],
                'google_lang_code': 'mr',
                'rate': 160,
                'volume': 0.9
            },
            'ta-IN': {
                'name': 'Tamil (India)',
                'voice_names': ['Microsoft Heera Desktop', 'Microsoft Valluvar Desktop'],
                'google_lang_code': 'ta',
                'rate': 150,
                'volume': 0.9
            },
            'gu-IN': {
                'name': 'Gujarati (India)',
                'voice_names': ['Microsoft Hemant Desktop'],
                'google_lang_code': 'gu',
                'rate': 160,
                'volume': 0.9
            },
            'kn-IN': {
                'name': 'Kannada (India)',
                'voice_names': ['Microsoft Heera Desktop'],
                'google_lang_code': 'kn',
                'rate': 150,
                'volume': 0.9
            },
            'ml-IN': {
                'name': 'Malayalam (India)',
                'voice_names': ['Microsoft Heera Desktop'],
                'google_lang_code': 'ml',
                'rate': 150,
                'volume': 0.9
            },
            'pa-IN': {
                'name': 'Punjabi (India)',
                'voice_names': ['Microsoft Hemant Desktop'],
                'google_lang_code': 'pa',
                'rate': 160,
                'volume': 0.9
            },
            'or-IN': {
                'name': 'Odia (India)',
                'voice_names': ['Microsoft Hemant Desktop'],
                'google_lang_code': 'or',
                'rate': 150,
                'volume': 0.9
            },
            'as-IN': {
                'name': 'Assamese (India)',
                'voice_names': ['Microsoft Hemant Desktop'],
                'google_lang_code': 'as',
                'rate': 150,
                'volume': 0.9
            },
            'ur-IN': {
                'name': 'Urdu (India)',
                'voice_names': ['Microsoft Hemant Desktop'],
                'google_lang_code': 'ur',
                'rate': 160,
                'volume': 0.9
            },
            'ne-IN': {
                'name': 'Nepali (India)',
                'voice_names': ['Microsoft Hemant Desktop'],
                'google_lang_code': 'ne',
                'rate': 150,
                'volume': 0.9
            },
        }
        
        # Language to ISO code mapping
        self.language_iso_codes = {
            'en-US': 'en', 'en-IN': 'en',
            'hi-IN': 'hi', 'bn-IN': 'bn', 'te-IN': 'te',
            'mr-IN': 'mr', 'ta-IN': 'ta', 'gu-IN': 'gu',
            'kn-IN': 'kn', 'ml-IN': 'ml', 'pa-IN': 'pa',
            'or-IN': 'or', 'as-IN': 'as', 'ur-IN': 'ur',
            'ne-IN': 'ne'
        }
        
        # Common phrases in different languages
        self.common_phrases = {
            'en-US': {
                'greeting': 'Hello! How can I help you today?',
                'acknowledge': 'Yes, I understand.',
                'error': 'I apologize, but I encountered an error.',
                'goodbye': 'Goodbye! Have a great day!',
                'listening': 'I am listening for your command.',
                'processing': 'Please wait while I process your request.',
                'completed': 'Task completed successfully.'
            },
            'hi-IN': {
                'greeting': 'नमस्ते! आज मैं आपकी कैसे सहायता कर सकता हूं?',
                'acknowledge': 'हां, मैं समझ गया।',
                'error': 'मुझे खेद है, लेकिन मुझे एक त्रुटि का सामना करना पड़ा।',
                'goodbye': 'अलविदा! आपका दिन शुभ हो!',
                'listening': 'मैं आपके आदेश का इंतजार कर रहा हूं।',
                'processing': 'कृपया प्रतीक्षा करें जब तक मैं आपके अनुरोध को संसाधित करता हूं।',
                'completed': 'कार्य सफलतापूर्वक पूरा हुआ।'
            },
            'bn-IN': {
                'greeting': 'নমস্কার! আজ আমি কীভাবে আপনাকে সাহায্য করতে পারি?',
                'acknowledge': 'হ্যাঁ, আমি বুঝেছি।',
                'error': 'আমি দুঃখিত, কিন্তু আমি একটি ত্রুটির সম্মুখীন হয়েছি।',
                'goodbye': 'বিদায়! আপনার দিনটি ভালো কাটুক!',
                'listening': 'আমি আপনার আদেশের জন্য অপেক্ষা করছি।',
                'processing': 'দয়া করে অপেক্ষা করুন যখন আমি আপনার অনুরোধ প্রক্রিয়া করি।',
                'completed': 'কাজ সফলভাবে সম্পন্ন হয়েছে।'
            },
            'te-IN': {
                'greeting': 'నమస్కారం! ఈరోజు నేను మీకు ఎలా సహాయం చేయగలను?',
                'acknowledge': 'అవును, నాకు అర్థమైంది.',
                'error': 'క్షమించండి, కానీ నేను ఒక లోపాన్ని ఎదుర్కొన్నాను.',
                'goodbye': 'వీడ్కోలు! మీ రోజు మంచిగా గడుగుతుంది!',
                'listening': 'నేను మీ ఆదేశం కోసం వింటున్నాను.',
                'processing': 'నేను మీ అభ్యర్థనను ప్రాసెస్ చేస్తున్నప్పుడు దయచేసి వేచి ఉండండి.',
                'completed': 'పని విజయవంతంగా పూర్తయింది.'
            },
            'ta-IN': {
                'greeting': 'வணக்கம்! இன்று நான் உங்களுக்கு எவ்வாறு உதவ முடியும்?',
                'acknowledge': 'ஆம், நான் புரிந்துகொண்டேன்.',
                'error': 'மன்னிக்கவும், ஆனால் நான் ஒரு பிழையை எதிர்கொண்டேன்.',
                'goodbye': 'வணக்கம்! உங்கள் நாள் நன்றாக இருக்கட்டும்!',
                'listening': 'நான் உங்கள் கட்டளைக்காக காத்திருக்கிறேன்.',
                'processing': 'நான் உங்கள் கோரிக்கையை செயல்படுத்தும்போது தயவுசெய்து காத்திருங்கள்.',
                'completed': 'பணி வெற்றிகரமாக நிறைவேற்றப்பட்டது.'
            }
        }
        
        # Configure voice properties
        self._configure_voice()
        
        # Speech queue for handling multiple requests
        self.speech_queue = queue.Queue()
        self.is_speaking = False
        self.speech_thread = None
        
        # Start speech processing thread
        self._start_speech_thread()
        
        self.logger.info(f"Multi-Language TTS Engine initialized with {len(self.supported_languages)} languages")
    
    def get_supported_languages(self) -> Dict[str, str]:
        """Get list of supported languages."""
        return {code: info['name'] for code, info in self.supported_languages.items()}
    
    def set_language(self, language_code: str) -> bool:
        """
        Set the current language for TTS.
        
        Args:
            language_code: Language code (e.g., 'hi-IN', 'en-US')
            
        Returns:
            bool: True if language was set successfully
        """
        if language_code in self.supported_languages:
            self.current_language = language_code
            self._configure_voice()
            self.logger.info(f"TTS language set to: {self.supported_languages[language_code]['name']}")
            return True
        else:
            self.logger.error(f"Unsupported language code: {language_code}")
            return False
    
    def _configure_voice(self) -> None:
        """Configure voice properties for current language."""
        try:
            lang_config = self.supported_languages[self.current_language]
            
            # Set speech rate
            rate = self.config.get('rate', lang_config['rate'])
            self.engine.setProperty('rate', rate)
            
            # Set volume
            volume = self.config.get('volume', lang_config['volume'])
            self.engine.setProperty('volume', volume)
            
            # Try to set language-specific voice
            voices = self.engine.getProperty('voices')
            voice_set = False
            
            if voices:
                # Try to find a voice that matches the language
                for voice_name in lang_config['voice_names']:
                    for voice in voices:
                        if voice_name.lower() in voice.name.lower():
                            self.engine.setProperty('voice', voice.id)
                            self.logger.info(f"Voice set to: {voice.name}")
                            voice_set = True
                            break
                    if voice_set:
                        break
                
                # If no specific voice found, use default
                if not voice_set:
                    voice_index = self.config.get('voice_index', 0)
                    if len(voices) > voice_index:
                        self.engine.setProperty('voice', voices[voice_index].id)
                        self.logger.info(f"Using default voice: {voices[voice_index].name}")
                    else:
                        self.logger.warning("No suitable voice found, using system default")
            
        except Exception as e:
            self.logger.error(f"Error configuring voice: {e}")
    
    def get_available_voices(self) -> List[Dict[str, Any]]:
        """
        Get list of available voices on the system.
        
        Returns:
            List of dictionaries containing voice information
        """
        voices = []
        try:
            system_voices = self.engine.getProperty('voices')
            for i, voice in enumerate(system_voices):
                voice_info = {
                    'index': i,
                    'id': voice.id,
                    'name': voice.name,
                    'language': getattr(voice, 'languages', ['Unknown'])[0] if hasattr(voice, 'languages') else 'Unknown',
                    'gender': getattr(voice, 'gender', 'Unknown'),
                    'supported_languages': []
                }
                
                # Map voice to supported languages
                for lang_code, lang_info in self.supported_languages.items():
                    if any(vname.lower() in voice.name.lower() for vname in lang_info['voice_names']):
                        voice_info['supported_languages'].append(lang_code)
                
                voices.append(voice_info)
                
        except Exception as e:
            self.logger.error(f"Error getting available voices: {e}")
        
        return voices
    
    def translate_text(self, text: str, target_language: str) -> str:
        """
        Translate text to target language.
        
        Args:
            text: Text to translate
            target_language: Target language code
            
        Returns:
            str: Translated text
        """
        # If no translator available, return original text
        if not self.translator:
            self.logger.debug("Translation skipped - translator not available")
            return text
            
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
    
    def speak_multilingual(self, text: str, language_code: str = None, priority: bool = False) -> bool:
        """
        Speak text in specified language.
        
        Args:
            text: Text to speak
            language_code: Language to speak in (None for current language)
            priority: If True, add to front of queue
            
        Returns:
            bool: True if text was queued successfully
        """
        try:
            if not text or not text.strip():
                return False
            
            # Use current language if none specified
            if not language_code:
                language_code = self.current_language
            
            # Translate if auto_translate is enabled and target language differs
            processed_text = text
            if (self.auto_translate and 
                language_code != self.current_language and 
                language_code in self.supported_languages):
                
                processed_text = self.translate_text(text, language_code)
            
            # Clean text for better speech
            cleaned_text = self._clean_text_for_speech(processed_text, language_code)
            
            # Queue the speech request
            speech_request = {
                'text': cleaned_text,
                'language': language_code,
                'priority': priority
            }
            
            if priority:
                self._clear_queue()
                self.speech_queue.put(('priority', speech_request))
            else:
                self.speech_queue.put(('normal', speech_request))
            
            self.logger.debug(f"Text queued for speech in {self.supported_languages.get(language_code, language_code)}: {cleaned_text[:50]}...")
            return True
            
        except Exception as e:
            self.logger.error(f"Error queuing multilingual speech: {e}")
            return False
    
    def speak_phrase(self, phrase_key: str, language_code: str = None) -> bool:
        """
        Speak a common phrase in specified language.
        
        Args:
            phrase_key: Key of the phrase to speak
            language_code: Language to speak in (None for current language)
            
        Returns:
            bool: True if successful
        """
        if not language_code:
            language_code = self.current_language
        
        # Get phrase in target language
        if language_code in self.common_phrases and phrase_key in self.common_phrases[language_code]:
            text = self.common_phrases[language_code][phrase_key]
        elif phrase_key in self.common_phrases.get('en-US', {}):
            # Fallback to English phrase and translate
            text = self.common_phrases['en-US'][phrase_key]
            if language_code != 'en-US':
                text = self.translate_text(text, language_code)
        else:
            self.logger.warning(f"Phrase '{phrase_key}' not found")
            return False
        
        return self.speak_multilingual(text, language_code, priority=True)
    
    def speak_immediately_multilingual(self, text: str, language_code: str = None) -> bool:
        """
        Speak text immediately in specified language, bypassing the queue.
        
        Args:
            text: Text to speak
            language_code: Language to speak in (None for current language)
            
        Returns:
            bool: True if speech was successful
        """
        try:
            if not text or not text.strip():
                return False
            
            if not language_code:
                language_code = self.current_language
            
            # Stop current speech
            self.stop_speaking()
            
            # Set language if different from current
            original_language = self.current_language
            if language_code != self.current_language:
                self.set_language(language_code)
            
            # Translate if needed
            processed_text = text
            if self.auto_translate and language_code != original_language:
                processed_text = self.translate_text(text, language_code)
            
            # Clean and speak text
            cleaned_text = self._clean_text_for_speech(processed_text, language_code)
            
            self.is_speaking = True
            self.engine.say(cleaned_text)
            self.engine.runAndWait()
            self.is_speaking = False
            
            # Restore original language if changed
            if language_code != original_language:
                self.set_language(original_language)
            
            self.logger.info(f"Spoke immediately in {self.supported_languages.get(language_code, language_code)}: {cleaned_text[:50]}...")
            return True
            
        except Exception as e:
            self.logger.error(f"Error speaking immediately: {e}")
            self.is_speaking = False
            return False
    
    def _clean_text_for_speech(self, text: str, language_code: str) -> str:
        """
        Clean and prepare text for better speech synthesis.
        
        Args:
            text: Raw text to clean
            language_code: Language code for language-specific cleaning
            
        Returns:
            str: Cleaned text
        """
        # Basic cleaning
        text = text.replace('\\n', '. ')
        text = text.replace('\\t', ' ')
        text = text.replace('  ', ' ')
        
        # Handle URLs
        text = text.replace('http://', 'h t t p ')
        text = text.replace('https://', 'h t t p s ')
        text = text.replace('www.', 'w w w dot ')
        
        # Language-specific cleaning
        if language_code.startswith('hi'):
            # Hindi-specific adjustments
            text = text.replace('।', '.')
        elif language_code.startswith('bn'):
            # Bengali-specific adjustments
            text = text.replace('।', '.')
        elif language_code.startswith('ta'):
            # Tamil-specific adjustments
            text = text.replace('।', '.')
        elif language_code.startswith('te'):
            # Telugu-specific adjustments
            text = text.replace('।', '.')
        
        # Handle common abbreviations (language-aware)
        if language_code.startswith('en'):
            text = text.replace('e.g.', 'for example')
            text = text.replace('i.e.', 'that is')
            text = text.replace('etc.', 'etcetera')
        
        # Limit length to prevent very long speech
        max_length = 500
        if len(text) > max_length:
            text = text[:max_length] + "..."
        
        return text.strip()
    
    def _start_speech_thread(self) -> None:
        """Start the background thread for processing speech queue."""
        def speech_worker():
            while True:
                try:
                    # Get next item from queue
                    priority, speech_request = self.speech_queue.get(timeout=1)
                    
                    if speech_request is None:  # Shutdown signal
                        break
                    
                    text = speech_request['text']
                    language = speech_request['language']
                    
                    # Set language for this speech
                    original_language = self.current_language
                    if language != self.current_language:
                        self.set_language(language)
                    
                    # Speak the text
                    self.is_speaking = True
                    self.engine.say(text)
                    self.engine.runAndWait()
                    self.is_speaking = False
                    
                    # Restore original language if changed
                    if language != original_language:
                        self.set_language(original_language)
                    
                    # Mark task as done
                    self.speech_queue.task_done()
                    
                except queue.Empty:
                    continue
                except Exception as e:
                    self.logger.error(f"Error in speech worker: {e}")
                    self.is_speaking = False
        
        self.speech_thread = threading.Thread(target=speech_worker, daemon=True)
        self.speech_thread.start()
        self.logger.info("Multilingual speech processing thread started")
    
    def _clear_queue(self) -> None:
        """Clear the speech queue."""
        while not self.speech_queue.empty():
            try:
                self.speech_queue.get_nowait()
            except queue.Empty:
                break
    
    def stop_speaking(self) -> None:
        """Stop current speech and clear the queue."""
        try:
            self.engine.stop()
            self._clear_queue()
            self.is_speaking = False
            self.logger.info("Multilingual speech stopped")
        except Exception as e:
            self.logger.error(f"Error stopping speech: {e}")
    
    def is_busy(self) -> bool:
        """Check if the TTS engine is currently speaking."""
        return self.is_speaking or not self.speech_queue.empty()
    
    def wait_until_done(self, timeout: Optional[float] = None) -> bool:
        """Wait until all queued speech is complete."""
        start_time = time.time()
        
        while self.is_busy():
            if timeout and (time.time() - start_time) > timeout:
                return False
            time.sleep(0.1)
        
        return True
    
    def test_speech_multilingual(self) -> bool:
        """
        Test the TTS engine with multiple languages.
        
        Returns:
            bool: True if test successful
        """
        try:
            test_languages = ['en-US', 'hi-IN', 'bn-IN']
            test_phrases = {
                'en-US': "Multilingual text to speech test successful.",
                'hi-IN': "बहुभाषी पाठ से भाषण परीक्षण सफल।",
                'bn-IN': "বহুভাষিক পাঠ থেকে বক্তৃতা পরীক্ষা সফল।"
            }
            
            for lang in test_languages:
                if lang in self.supported_languages:
                    text = test_phrases.get(lang, "Test successful")
                    self.speak_immediately_multilingual(text, lang)
                    time.sleep(1)  # Brief pause between languages
            
            self.logger.info("Multilingual TTS test completed")
            return True
            
        except Exception as e:
            self.logger.error(f"Multilingual TTS test failed: {e}")
            return False
    
    def get_current_language(self) -> str:
        """Get current language code."""
        return self.current_language
    
    def get_current_language_name(self) -> str:
        """Get current language name."""
        return self.supported_languages.get(self.current_language, {}).get('name', 'Unknown')
    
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
            
            self.logger.info("Multilingual TTS Engine shutdown complete")
            
        except Exception as e:
            self.logger.error(f"Error during multilingual TTS shutdown: {e}")


if __name__ == "__main__":
    # Test the multilingual text-to-speech module
    import yaml
    
    # Load configuration
    try:
        with open('../../config/config.yaml', 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        config = {
            'multilingual_text_to_speech': {
                'engine': 'sapi5',
                'default_language': 'en-US',
                'auto_translate': True,
                'rate': 200,
                'volume': 0.9
            }
        }
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    try:
        # Test multilingual TTS
        tts = MultilingualTextToSpeechEngine(config)
        
        print("Supported languages:")
        for code, name in tts.get_supported_languages().items():
            print(f"  {code}: {name}")
        
        print("\\nAvailable voices:")
        voices = tts.get_available_voices()
        for voice in voices[:5]:  # Show first 5 voices
            print(f"  {voice['name']} - Supports: {voice['supported_languages']}")
        
        print(f"\\nCurrent language: {tts.get_current_language_name()}")
        
        print("\\nTesting multilingual TTS...")
        if tts.test_speech_multilingual():
            print("Multilingual TTS test passed!")
        else:
            print("Multilingual TTS test failed!")
        
        print("\\nTesting common phrases...")
        tts.speak_phrase('greeting', 'en-US')
        time.sleep(2)
        tts.speak_phrase('greeting', 'hi-IN')
        time.sleep(2)
        tts.speak_phrase('greeting', 'bn-IN')
        
        # Wait for all speech to complete
        tts.wait_until_done(timeout=10)
        
        print("\\nTest completed!")
        
        # Shutdown
        tts.shutdown()
        
    except Exception as e:
        print(f"Test failed: {e}")
