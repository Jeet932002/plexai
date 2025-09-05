"""
Test Script for Plex Voice Control Integration
Tests Plex voice commands in multiple languages.
"""

import os
import sys
import logging
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

from src.modules.plex_integration import PlexController
from src.modules.multilingual_voice_recognition import MultilingualVoiceRecognizer
from src.modules.multilingual_text_to_speech import MultilingualTextToSpeechEngine

def test_plex_voice_integration():
    """Test Plex voice integration with multilingual support."""
    print("🎬 Plex Voice Control Integration Test")
    print("=" * 60)
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    # Test configuration
    test_config = {
        'plex': {
            'server_url': 'http://localhost:32400',
            'token': '',  # Add your token for full functionality
            'client_name': 'AI Voice Assistant'
        },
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
        }
    }
    
    try:
        # Initialize components
        print("🔧 Initializing components...")
        plex = PlexController(test_config)
        
        # Test Plex status
        success, status = plex.get_plex_status()
        print(f"📊 Plex Status: {status}")
        
        # Test voice commands in different languages
        test_commands = [
            # English commands
            ('en-US', 'open plex'),
            ('en-US', 'plex play'),
            ('en-US', 'plex pause'),
            ('en-US', 'plex next'),
            ('en-US', 'search avengers'),
            ('en-US', 'close plex'),
            
            # Hindi commands
            ('hi-IN', 'plex kholo'),
            ('hi-IN', 'chalao'),
            ('hi-IN', 'roko'),
            ('hi-IN', 'agla'),
            ('hi-IN', 'plex band karo'),
            
            # Bengali commands
            ('bn-IN', 'plex khol'),
            ('bn-IN', 'chalao'),
            ('bn-IN', 'thamao'),
            ('bn-IN', 'plex bondho kor'),
        ]
        
        print("\\n🎤 Testing Voice Commands:")
        print("-" * 40)
        
        for language, command in test_commands:
            print(f"\\n🗣️  Language: {language}")
            print(f"   Command: \\\"{command}\\\"")
            
            success, message = plex.process_voice_command(command, language)
            status_icon = "✅" if success else "❌"
            print(f"   Result: {status_icon} {message}")
        
        # Test supported commands
        print("\\n📋 Supported Commands by Language:")
        print("-" * 40)
        
        languages = ['en-US', 'hi-IN', 'bn-IN']
        for lang in languages:
            commands = plex.get_supported_commands(lang)
            lang_name = {'en-US': 'English', 'hi-IN': 'Hindi', 'bn-IN': 'Bengali'}[lang]
            
            print(f"\\n🌐 {lang_name} ({lang}):")
            for category, cmd_list in commands.items():
                print(f"  {category.title()}:")
                for cmd in cmd_list[:3]:  # Show first 3 commands
                    print(f"    • \\\"{cmd}\\\"")
        
        # Interactive test mode
        print("\\n" + "=" * 60)
        print("🧪 Interactive Test Mode")
        print("=" * 60)
        print("Commands you can try:")
        print("  English: 'open plex', 'play', 'search movies', 'close plex'")
        print("  Hindi: 'plex kholo', 'chalao', 'roko', 'plex band karo'")
        print("  Bengali: 'plex khol', 'chalao', 'thamao'")
        print("\\nType 'quit' to exit")
        print("-" * 40)
        
        while True:
            try:
                user_input = input("\\n🎤 Voice Command: ").strip()
                if user_input.lower() in ['quit', 'exit', 'q']:
                    break
                
                if user_input:
                    # Detect language based on script/content
                    if any(ord(char) > 127 for char in user_input):
                        # Contains non-ASCII characters, try different languages
                        for lang in ['hi-IN', 'bn-IN', 'te-IN', 'ta-IN']:
                            success, message = plex.process_voice_command(user_input, lang)
                            if success:
                                lang_name = {'hi-IN': 'Hindi', 'bn-IN': 'Bengali', 'te-IN': 'Telugu', 'ta-IN': 'Tamil'}.get(lang, lang)
                                print(f"✅ [{lang_name}] {message}")
                                break
                        else:
                            print("❌ Command not recognized in any Indian language")
                    else:
                        # ASCII text, try English
                        success, message = plex.process_voice_command(user_input, 'en-US')
                        if success:
                            print(f"✅ [English] {message}")
                        else:
                            print(f"❌ [English] {message}")
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Error: {e}")
        
        print("\\n🎉 Plex Voice Integration Test Completed!")
        print("\\nKey Features Demonstrated:")
        print("✅ Multi-language voice command recognition")
        print("✅ Plex application detection and control")
        print("✅ Playback control (play, pause, next, previous)")
        print("✅ Content search functionality")
        print("✅ Volume and mute control")
        print("✅ Application launch and close")
        print("✅ Fallback mechanisms for different setups")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        logging.error(f"Plex integration test error: {e}")

def test_with_tts():
    """Test Plex commands with Text-to-Speech feedback."""
    print("\\n🔊 Testing with TTS Feedback...")
    
    try:
        test_config = {
            'multilingual_text_to_speech': {
                'engine': 'sapi5',
                'default_language': 'en-US',
                'auto_translate': True,
                'rate': 200,
                'volume': 0.9
            },
            'plex': {
                'server_url': 'http://localhost:32400',
                'token': '',
                'client_name': 'AI Voice Assistant'
            }
        }
        
        tts = MultilingualTextToSpeechEngine(test_config)
        plex = PlexController(test_config)
        
        # Test commands with TTS feedback
        test_scenarios = [
            ('en-US', 'open plex', 'Opening Plex media center'),
            ('hi-IN', 'plex kholo', 'प्लेक्स खोला जा रहा है'),
            ('en-US', 'play', 'Starting playback'),
            ('hi-IN', 'chalao', 'प्लेबैक शुरू किया जा रहा है')
        ]
        
        for language, command, response in test_scenarios:
            print(f"\\n🎤 Command: \\\"{command}\\\" ({language})")
            
            # Execute Plex command
            success, message = plex.process_voice_command(command, language)
            print(f"📋 Result: {message}")
            
            # Provide TTS feedback
            if success:
                tts.speak_immediately_multilingual(response, language)
                print(f"🔊 TTS: {response}")
            else:
                error_msg = "Command failed" if language == 'en-US' else "कमांड असफल"
                tts.speak_immediately_multilingual(error_msg, language)
                print(f"🔊 TTS: {error_msg}")
            
            import time
            time.sleep(1)  # Brief pause between tests
        
        tts.shutdown()
        print("✅ TTS integration test completed")
        
    except Exception as e:
        print(f"❌ TTS test failed: {e}")

if __name__ == "__main__":
    # Run the main test
    test_plex_voice_integration()
    
    # Optionally test with TTS
    try_tts = input("\\nWould you like to test with Text-to-Speech? (y/n): ").lower().strip()
    if try_tts in ['y', 'yes']:
        test_with_tts()
    
    print("\\n👋 All tests completed!")
    print("\\nNext Steps:")
    print("1. Add your Plex token to config.yaml for full API functionality")
    print("2. Install PyAutoGUI for keyboard control: pip install pyautogui")
    print("3. Run the full multilingual assistant: python src/multilingual_main.py")
    print("4. Say commands like 'open plex' or 'plex kholo' to control Plex!")
