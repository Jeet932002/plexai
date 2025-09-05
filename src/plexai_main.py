"""
PlexAI - Multilingual AI Voice Assistant
Complete voice assistant with Plex media control and support for all Indian languages.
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
import time

# Add modules to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))

from modules.multilingual_voice_recognition import MultilingualVoiceRecognizer
from modules.multilingual_text_to_speech import MultilingualTextToSpeechEngine
from modules.openai_integration import OpenRouterAssistant
from modules.command_processor import CommandProcessor
from modules.visual_interface import SiriLikeAnimation

class PlexAI:
    def __init__(self, config_path: str = None):
        """
        Initialize PlexAI - Multilingual AI Voice Assistant.
        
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
        self.tts_engine = None
        self.openrouter_assistant = None
        self.command_processor = None
        self.visual_interface = None
        
        # Application state
        self.is_running = False
        self.current_language = self.config.get('multilingual_voice_recognition', {}).get('default_language', 'en-US')
        self.auto_language_switching = True
        
        # Language-specific wake words from config
        self.multilingual_commands = self.config.get('multilingual_commands', {})
        
        # Initialize all components
        self._initialize_components()
        
        # Setup signal handlers for graceful shutdown
        self._setup_signal_handlers()
        
        self.logger.info("PlexAI - Multilingual AI Voice Assistant initialized successfully")
        self.logger.info(f"Supported languages: {len(self.voice_recognizer.get_supported_languages())}")
        for code, name in self.voice_recognizer.get_supported_languages().items():
            self.logger.debug(f"  {code}: {name}")
    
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
            'multilingual_voice_recognition': {
                'energy_threshold': 300,
                'dynamic_energy_threshold': True,
                'pause_threshold': 0.8,
                'default_language': 'en-US',
                'auto_detect_language': True
            },
            'multilingual_text_to_speech': {
                'engine': 'sapi5',
                'default_language': 'en-US',
                'auto_translate': True,
                'rate': 200,
                'volume': 0.9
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
                'file': 'logs/multilingual_assistant.log'
            },
            'language_detection': {
                'auto_detect': True,
                'confidence_threshold': 0.7,
                'fallback_language': 'en-US'
            }
        }
    
    def _setup_logging(self) -> None:
        """Setup logging configuration."""
        logging_config = self.config.get('logging', {})
        log_level = logging_config.get('level', 'INFO').upper()
        log_file = logging_config.get('file', 'logs/multilingual_assistant.log')
        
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
        logging.getLogger('googletrans').setLevel(logging.WARNING)
    
    def _initialize_components(self) -> None:
        """Initialize all assistant components."""
        try:
            # Initialize Visual Interface first (for visual feedback)
            self.logger.info("Initializing Visual Interface...")
            self.visual_interface = SiriLikeAnimation(self.config)
            
            # Initialize Multi-Language Text-to-Speech (for error announcements)
            self.logger.info("Initializing Multi-Language Text-to-Speech engine...")
            self.tts_engine = MultilingualTextToSpeechEngine(self.config)
            
            # Initialize Multi-Language Voice Recognition
            self.logger.info("Initializing Multi-Language Voice Recognition...")
            self.voice_recognizer = MultilingualVoiceRecognizer(self.config)
            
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
            
            self.logger.info("All multilingual components initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize components: {e}")
            if self.tts_engine:
                self.tts_engine.speak_immediately_multilingual(f"Initialization error: {str(e)}", self.current_language)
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
        """Start the multi-language voice assistant."""
        if self.is_running:
            self.logger.warning("Assistant is already running")
            return
        
        self.logger.info("Starting Multi-Language AI Voice Assistant...")
        
        # Announce startup in current language
        startup_message = self._get_localized_message('startup')
        self.tts_engine.speak_multilingual(startup_message, self.current_language)
        
        # Test microphone with multilingual support
        if not self.voice_recognizer.test_microphone_multilingual():
            error_msg = self._get_localized_message('microphone_error')
            self.logger.error("Multilingual microphone test failed")
            self.tts_engine.speak_immediately_multilingual(error_msg, self.current_language)
            return
        
        self.is_running = True
        
        # Start listening loop
        ready_message = self._get_localized_message('ready')
        self.tts_engine.speak_multilingual(ready_message, self.current_language)
        self.logger.info(f"Ready! Listening in {self.voice_recognizer.get_current_language_name()}")
        
        # Show supported wake words
        self._announce_wake_words()
        
        try:
            self._main_loop()
        except KeyboardInterrupt:
            self.logger.info("Interrupted by user")
        except Exception as e:
            self.logger.error(f"Error in main loop: {e}")
            error_msg = self._get_localized_message('error')
            self.tts_engine.speak_immediately_multilingual(error_msg, self.current_language)
        finally:
            self.shutdown()
    
    def _main_loop(self) -> None:
        """Main multilingual listening and processing loop."""
        while self.is_running:
            try:
                # Listen for wake word in any supported language
                wake_detected, detected_language = self.voice_recognizer.listen_for_wake_word_multilingual()
                
                if wake_detected:
                    # Show activation animation
                    if self.visual_interface:
                        self.visual_interface.show_activation_animation("Listening...", "listening")
                    # Update current language if different
                    if detected_language != self.current_language and self.auto_language_switching:
                        self.current_language = detected_language
                        self.tts_engine.set_language(detected_language)
                        self.logger.info(f"Switched to {self.voice_recognizer.get_supported_languages()[detected_language]}")
                    
                    self._handle_wake_word_detected(detected_language)
                    
            except Exception as e:
                self.logger.error(f"Error in main loop iteration: {e}")
                continue
    
    def _handle_wake_word_detected(self, detected_language: str) -> None:
        """Handle wake word detection and process command."""
        try:
            # Acknowledge wake word in detected language
            acknowledge_msg = self._get_localized_message('acknowledge', detected_language)
            self.tts_engine.speak_multilingual(acknowledge_msg, detected_language, priority=True)
            
            # Update visual feedback
            if self.visual_interface:
                self.visual_interface.update_state("thinking", "Processing command...")
            
            # Listen for command in multiple languages
            result = self.voice_recognizer.listen_for_command_multilingual()
            
            if not result:
                no_command_msg = self._get_localized_message('no_command', detected_language)
                self.tts_engine.speak_multilingual(no_command_msg, detected_language)
                return
            
            command, command_language = result
            self.logger.info(f"Processing command in {self.voice_recognizer.get_supported_languages()[command_language]}: {command}")
            
            # Update current language if command was in different language
            if command_language != self.current_language and self.auto_language_switching:
                self.current_language = command_language
                self.tts_engine.set_language(command_language)
            
            # Check for language switching commands
            if self._handle_language_switching_command(command, command_language):
                return
            
            # Process the command
            self._process_multilingual_command(command, command_language)
            
        except Exception as e:
            self.logger.error(f"Error handling wake word: {e}")
            error_msg = self._get_localized_message('error', detected_language)
            self.tts_engine.speak_multilingual(error_msg, detected_language)
    
    def _handle_language_switching_command(self, command: str, command_language: str) -> bool:
        """
        Handle language switching commands.
        
        Returns:
            bool: True if command was a language switching command
        """
        language_commands = self.multilingual_commands.get('language_switching', {})
        
        for target_lang, switch_phrases in language_commands.items():
            for phrase in switch_phrases:
                if phrase.lower() in command.lower():
                    if target_lang != self.current_language:
                        self.current_language = target_lang
                        self.voice_recognizer.set_language(target_lang)
                        self.tts_engine.set_language(target_lang)
                        
                        # Announce language switch
                        switch_msg = self._get_localized_message('language_switched', target_lang)
                        self.tts_engine.speak_multilingual(switch_msg, target_lang, priority=True)
                        self.logger.info(f"Language switched to {self.voice_recognizer.get_supported_languages()[target_lang]}")
                    else:
                        already_msg = self._get_localized_message('already_in_language', target_lang)
                        self.tts_engine.speak_multilingual(already_msg, target_lang)
                    
                    return True
        
        return False
    
    def _process_multilingual_command(self, command: str, command_language: str) -> None:
        """Process a voice command in any supported language."""
        try:
            # Analyze intent using OpenRouter (with language context)
            intent_analysis = self.openrouter_assistant.analyze_intent(
                command, 
                context={'language': command_language, 'timestamp': str(self._get_current_time())}
            )
            self.logger.info(f"Intent analysis: {intent_analysis}")
            
            # Check if this requires system action
            if intent_analysis.get('requires_system_action', False):
                success, result = self.command_processor.execute_command(intent_analysis)
                
                if success:
                    # Command executed successfully
                    success_msg = self._get_localized_message('task_completed', command_language)
                    if result:
                        response = f"{success_msg} {result}"
                    else:
                        response = success_msg
                    self.logger.info(f"Command executed successfully: {result}")
                else:
                    # Command failed
                    error_msg = self._get_localized_message('task_failed', command_language)
                    response = f"{error_msg} {result}"
                    self.logger.warning(f"Command execution failed: {result}")
                
                # Update visual feedback for speaking
                if self.visual_interface:
                    self.visual_interface.update_state("speaking", "Responding...")
                    self.visual_interface.pulse_for_speech(0.8)
                
                # Speak the result in command language
                self.tts_engine.speak_multilingual(response, command_language)
            else:
                # This is a conversation command, get AI response
                response = self.openrouter_assistant.process_command(
                    command,
                    context={
                        'language': command_language, 
                        'timestamp': str(self._get_current_time())
                    }
                )
                
                # Update visual feedback for AI response
                if self.visual_interface:
                    self.visual_interface.update_state("speaking", "AI Response")
                    self.visual_interface.pulse_for_speech(1.0)
                
                # Speak the AI response in command language
                self.tts_engine.speak_multilingual(response, command_language)
                self.logger.info(f"AI response in {command_language}: {response}")
                
                # Hide animation after response
                if self.visual_interface:
                    self.visual_interface.hide_animation(3.0)
                
        except Exception as e:
            error_msg = f"Error processing multilingual command: {e}"
            self.logger.error(error_msg)
            
            # Show error animation
            if self.visual_interface:
                self.visual_interface.update_state("error", "Error occurred")
            
            localized_error = self._get_localized_message('processing_error', command_language)
            self.tts_engine.speak_multilingual(localized_error, command_language)
            
            # Hide animation after error message
            if self.visual_interface:
                self.visual_interface.hide_animation(2.0)
    
    def _get_localized_message(self, message_key: str, language: str = None) -> str:
        """Get localized message for the specified language."""
        if not language:
            language = self.current_language
        
        # Default messages in different languages
        messages = {
            'en-US': {
                'startup': 'PlexAI starting up. Your multilingual voice assistant with Plex media control.',
                'ready': 'Ready! Say "Plex" in any supported language to activate me.',
                'acknowledge': 'Yes, how can I help you?',
                'no_command': 'I didn\'t hear anything. Please try again.',
                'error': 'Sorry, I encountered an error.',
                'microphone_error': 'Microphone test failed. Please check your microphone.',
                'language_switched': 'Language switched successfully.',
                'already_in_language': 'I am already speaking in this language.',
                'task_completed': 'Task completed successfully.',
                'task_failed': 'I couldn\'t complete that task.',
                'processing_error': 'I encountered an error while processing your request.',
                'goodbye': 'Goodbye! Have a great day!'
            },
            'hi-IN': {
                'startup': 'PlexAI शुरू हो रहा है। आपका बहुभाषी वॉयस असिस्टेंट Plex मीडिया नियंत्रण के साथ।',
                'ready': 'तैयार! मुझे सक्रिय करने के लिए "प्लेक्स" कहें।',
                'acknowledge': 'हां, मैं आपकी कैसे सहायता कर सकता हूं?',
                'no_command': 'मुझे कुछ सुनाई नहीं दिया। कृपया फिर से कोशिश करें।',
                'error': 'खेद है, मुझे एक त्रुटि का सामना करना पड़ा।',
                'microphone_error': 'माइक्रोफोन परीक्षण विफल। कृपया अपना माइक्रोफोन जांचें।',
                'language_switched': 'भाषा सफलतापूर्वक बदल गई।',
                'already_in_language': 'मैं पहले से ही इस भाषा में बोल रहा हूं।',
                'task_completed': 'कार्य सफलतापूर्वक पूरा हुआ।',
                'task_failed': 'मैं उस कार्य को पूरा नहीं कर सका।',
                'processing_error': 'आपके अनुरोध को संसाधित करते समय मुझे एक त्रुटि का सामना करना पड़ा।',
                'goodbye': 'अलविदा! आपका दिन शुभ हो!'
            },
            'bn-IN': {
                'startup': 'PlexAI শুরু হচ্ছে। Plex মিডিয়া নিয়ন্ত্রণসহ আপনার বহুভাষিক ভয়েস সহায়ক।',
                'ready': 'প্রস্তুত! আমাকে সক্রিয় করতে "প্লেক্স" বলুন।',
                'acknowledge': 'হ্যাঁ, আমি কীভাবে আপনাকে সাহায্য করতে পারি?',
                'no_command': 'আমি কিছু শুনতে পাইনি। দয়া করে আবার চেষ্টা করুন।',
                'error': 'দুঃখিত, আমি একটি ত্রুটির সম্মুখীন হয়েছি।',
                'microphone_error': 'মাইক্রোফোন পরীক্ষা ব্যর্থ। দয়া করে আপনার মাইক্রোফোন পরীক্ষা করুন।',
                'language_switched': 'ভাষা সফলভাবে পরিবর্তিত হয়েছে।',
                'already_in_language': 'আমি ইতিমধ্যে এই ভাষায় কথা বলছি।',
                'task_completed': 'কাজ সফলভাবে সম্পন্ন হয়েছে।',
                'task_failed': 'আমি সেই কাজটি সম্পূর্ণ করতে পারিনি।',
                'processing_error': 'আপনার অনুরোধ প্রক্রিয়াকরণে আমি একটি ত্রুটির সম্মুখীন হয়েছি।',
                'goodbye': 'বিদায়! আপনার দিনটি ভালো কাটুক!'
            },
            'te-IN': {
                'startup': 'బహుభాషా AI వాయిస్ అసిస్టెంట్ ప్రారంభమవుతోంది. నేను అనేక భారతీయ భాషలు మరియు ఇంగ్లీషులో అర్థం చేసుకోగలను మరియు మాట్లాడగలను.',
                'ready': 'సిద్ధం! నన్ను సక్రియం చేయడానికి ఏదైనా మద్దతు ఉన్న భాషలో వేక్ వర్డ్ చెప్పండి.',
                'acknowledge': 'అవును, నేను మీకు ఎలా సహాయం చేయగలను?',
                'no_command': 'నేను ఏమీ వినలేదు. దయచేసి మళ్ళీ ప్రయత్నించండి.',
                'error': 'క్షమించండి, నేను ఒక లోపాన్ని ఎదుర్కొన్నాను.',
                'microphone_error': 'మైక్రోఫోన్ పరీక్ష విఫలమైంది. దయచేసి మీ మైక్రోఫోన్ తనిఖీ చేయండి.',
                'language_switched': 'భాష విజయవంతంగా మార్చబడింది.',
                'already_in_language': 'నేను ఇప్పటికే ఈ భాషలో మాట్లాడుతున్నాను.',
                'task_completed': 'పని విజయవంతంగా పూర్తయింది.',
                'task_failed': 'నేను ఆ పనిని పూర్తి చేయలేకపోయాను.',
                'processing_error': 'మీ అభ్యర్థనను ప్రాసెస్ చేస్తున్నప్పుడు నేను ఒక లోపాన్ని ఎదుర్కొన్నాను.',
                'goodbye': 'వీడ్కోలు! మీ రోజు మంచిగా గడుగుతుంది!'
            },
            'ta-IN': {
                'startup': 'பலமொழி AI குரல் உதவியாளர் தொடங்குகிறது. நான் பல இந்திய மொழிகள் மற்றும் ஆங்கிலத்தில் புரிந்துகொள்ளவும் பேசவும் முடியும்.',
                'ready': 'தயார்! என்னை செயல்படுத்த ஏதேனும் ஆதரிக்கப்படும் மொழியில் எழுப்பும் சொல்லைச் சொல்லுங்கள்.',
                'acknowledge': 'ஆம், நான் உங்களுக்கு எப்படி உதவ முடியும்?',
                'no_command': 'நான் எதுவும் கேட்கவில்லை. தயவுசெய்து மீண்டும் முயற்சிக்கவும்.',
                'error': 'மன்னிக்கவும், நான் ஒரு பிழையை எதிர்கொண்டேன்.',
                'microphone_error': 'மைக்ரோஃபோன் சோதனை தோல்வியடைந்தது. தயவுசெய்து உங்கள் மைக்ரோஃபோனை சரிபார்க்கவும்.',
                'language_switched': 'மொழி வெற்றிகரமாக மாற்றப்பட்டது.',
                'already_in_language': 'நான் ஏற்கனவே இந்த மொழியில் பேசுகிறேன்.',
                'task_completed': 'பணி வெற்றிகரமாக நிறைவேற்றப்பட்டது.',
                'task_failed': 'நான் அந்த பணியை முடிக்க முடியவில்லை.',
                'processing_error': 'உங்கள் கோரிக்கையை செயலாக்கும்போது நான் ஒரு பிழையை எதிர்கொண்டேன்.',
                'goodbye': 'வணக்கம்! உங்கள் நாள் நன்றாக இருக்கட்டும்!'
            }
        }
        
        # Get message for language, fallback to English if not available
        lang_messages = messages.get(language, messages.get('en-US', {}))
        return lang_messages.get(message_key, messages['en-US'].get(message_key, message_key))
    
    def _announce_wake_words(self) -> None:
        """Announce supported wake words for current language."""
        wake_words = self.voice_recognizer.wake_words.get(self.current_language, [])
        if wake_words:
            # Show a few example wake words
            examples = wake_words[:3]  # Show first 3 wake words
            if self.current_language == 'en-US':
                announcement = f"You can say: {', '.join(examples)}"
            else:
                announcement = f"Wake words: {', '.join(examples)}"
            
            self.logger.info(f"Wake words for {self.current_language}: {', '.join(examples)}")
            # Don't speak this to avoid being too verbose
    
    def _get_current_time(self) -> str:
        """Get current time for context."""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    def test_multilingual_components(self) -> bool:
        """Test all multilingual components to ensure they're working."""
        self.logger.info("Testing all multilingual components...")
        
        tests_passed = 0
        total_tests = 4
        
        # Test Multilingual TTS
        try:
            if self.tts_engine.test_speech_multilingual():
                self.logger.info("✓ Multi-Language Text-to-Speech test passed")
                tests_passed += 1
            else:
                self.logger.error("✗ Multi-Language Text-to-Speech test failed")
        except Exception as e:
            self.logger.error(f"✗ Multi-Language Text-to-Speech test error: {e}")
        
        # Test Multilingual Voice Recognition
        try:
            if self.voice_recognizer.test_microphone_multilingual():
                self.logger.info("✓ Multi-Language Voice Recognition test passed")
                tests_passed += 1
            else:
                self.logger.error("✗ Multi-Language Voice Recognition test failed")
        except Exception as e:
            self.logger.error(f"✗ Multi-Language Voice Recognition test error: {e}")
        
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
        self.logger.info(f"Multilingual component tests completed: {tests_passed}/{total_tests} passed ({success_rate:.1f}%)")
        
        return tests_passed == total_tests
    
    def switch_language(self, language_code: str) -> bool:
        """
        Manually switch the assistant's language.
        
        Args:
            language_code: Target language code
            
        Returns:
            bool: True if language was switched successfully
        """
        if language_code in self.voice_recognizer.get_supported_languages():
            self.current_language = language_code
            self.voice_recognizer.set_language(language_code)
            self.tts_engine.set_language(language_code)
            
            switch_msg = self._get_localized_message('language_switched', language_code)
            self.tts_engine.speak_multilingual(switch_msg, language_code, priority=True)
            self.logger.info(f"Manually switched to {self.voice_recognizer.get_supported_languages()[language_code]}")
            return True
        else:
            self.logger.error(f"Unsupported language code: {language_code}")
            return False
    
    def get_supported_languages(self) -> Dict[str, str]:
        """Get all supported languages."""
        if self.voice_recognizer:
            return self.voice_recognizer.get_supported_languages()
        return {}
    
    def shutdown(self) -> None:
        """Shutdown the multilingual voice assistant gracefully."""
        if not self.is_running:
            return
        
        self.logger.info("Shutting down PlexAI...")
        self.is_running = False
        
        try:
            if self.visual_interface:
                self.visual_interface.show_quick_message("Goodbye!", 2.0, "info")
                
            if self.tts_engine:
                goodbye_msg = self._get_localized_message('goodbye', self.current_language)
                self.tts_engine.speak_immediately_multilingual(goodbye_msg, self.current_language)
                self.tts_engine.shutdown()
                
            if self.visual_interface:
                self.visual_interface.shutdown()
        except Exception as e:
            self.logger.error(f"Error shutting down multilingual components: {e}")
        
        self.logger.info("PlexAI shutdown complete")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current status of the multilingual assistant."""
        return {
            'running': self.is_running,
            'current_language': self.current_language,
            'current_language_name': self.voice_recognizer.get_current_language_name() if self.voice_recognizer else 'Unknown',
            'supported_languages': len(self.get_supported_languages()),
            'auto_language_switching': self.auto_language_switching,
            'components_initialized': all([
                self.voice_recognizer is not None,
                self.openrouter_assistant is not None,
                self.tts_engine is not None,
                self.command_processor is not None
            ]),
            'safe_mode': self.command_processor.safe_mode if self.command_processor else True
        }


def main():
    """Main entry point for the multilingual voice assistant."""
    print("=" * 70)
    print("PlexAI - Multilingual Voice Assistant")
    print("Complete voice assistant with Plex media control")
    print("=" * 70)
    print()
    
    try:
        # Initialize PlexAI assistant
        assistant = PlexAI()
        
        # Show supported languages
        print("Supported Languages:")
        for code, name in assistant.get_supported_languages().items():
            print(f"  {code}: {name}")
        print()
        
        # Test components
        print("Testing multilingual components...")
        if assistant.test_multilingual_components():
            print("All components working correctly!")
        else:
            print("Some components have issues. Check logs for details.")
        
        print()
        print("Starting multilingual voice assistant...")
        print("Press Ctrl+C to stop")
        print()
        print("You can speak in any of the supported languages!")
        print("The assistant will automatically detect and respond in the same language.")
        print()
        
        # Start the assistant
        assistant.start()
        
    except KeyboardInterrupt:
        print("\\n\\nGoodbye! धन्यवाद! ধন্যবাদ! நன்றி! వందనలు! ಧನ್ಯವಾದಗಳು!")
    except Exception as e:
        print(f"\\nFatal error: {e}")
        logging.error(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
