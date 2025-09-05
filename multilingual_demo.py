"""
Multi-Language AI Voice Assistant Demo
Comprehensive demonstration of all supported languages and features.
"""

import os
import sys
import logging
import time
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

from src.multilingual_main import MultilingualAIVoiceAssistant

def demo_language_support():
    """Demonstrate support for all Indian languages and English."""
    print("🌍 Multi-Language AI Voice Assistant Demo")
    print("=" * 60)
    
    try:
        # Initialize the assistant
        print("Initializing Multi-Language Voice Assistant...")
        assistant = MultilingualAIVoiceAssistant()
        
        # Show all supported languages
        print("\\n📋 Supported Languages:")
        languages = assistant.get_supported_languages()
        for i, (code, name) in enumerate(languages.items(), 1):
            print(f"  {i:2d}. {code}: {name}")
        
        print(f"\\n✅ Total languages supported: {len(languages)}")
        
        # Test TTS in different languages
        print("\\n🔊 Testing Text-to-Speech in multiple languages...")
        test_phrases = {
            'en-US': "Hello! This is a test of English text to speech.",
            'hi-IN': "नमस्ते! यह हिंदी टेक्स्ट टू स्पीच का परीक्षण है।",
            'bn-IN': "নমস্কার! এটি বাংলা টেক্সট টু স্পিচের পরীক্ষা।",
            'te-IN': "నమస్కారం! ఇది తెలుగు టెక్స్ట్ టు స్పీచ్ పరీక్ష.",
            'ta-IN': "வணக்கம்! இது தமிழ் உரையை பேச்சாக மாற்றும் சோதனை.",
            'mr-IN': "नमस्कार! हे मराठी मजकूरातून भाषणाची चाचणी आहे।",
            'gu-IN': "નમસ્તે! આ ગુજરાતી ટેક્સ્ટ ટુ સ્પીચનું પરીક્ષણ છે।",
            'kn-IN': "ನಮಸ್ತೆ! ಇದು ಕನ್ನಡ ಪಠ್ಯದಿಂದ ಭಾಷಣದ ಪರೀಕ್ಷೆ.",
            'ml-IN': "നമസ്തേ! ഇത് മലയാളം ടെക്സ്റ്റ് ടു സ്പീച്ച് പരീക്ഷയാണ്.",
            'pa-IN': "ਸਤ ਸ੍ਰੀ ਅਕਾਲ! ਇਹ ਪੰਜਾਬੀ ਟੈਕਸਟ ਟੂ ਸਪੀਚ ਦੀ ਜਾਂਚ ਹੈ।",
            'ur-IN': "السلام علیکم! یہ اردو ٹیکسٹ ٹو اسپیچ کا ٹیسٹ ہے۔"
        }
        
        for lang_code, phrase in test_phrases.items():
            if lang_code in languages:
                print(f"  🗣️  Testing {languages[lang_code]}...")
                assistant.tts_engine.speak_immediately_multilingual(phrase, lang_code)
                time.sleep(1)  # Brief pause between languages
        
        print("\\n✅ TTS demonstration completed!")
        
        # Demonstrate wake words
        print("\\n🎤 Wake Words by Language:")
        for lang_code, wake_words in assistant.voice_recognizer.wake_words.items():
            if lang_code in languages:
                print(f"  {languages[lang_code]}:")
                for wake_word in wake_words[:3]:  # Show first 3
                    print(f"    • {wake_word}")
        
        # Demonstrate language switching commands
        print("\\n🔄 Language Switching Commands:")
        lang_commands = assistant.multilingual_commands.get('language_switching', {})
        for lang_code, commands in lang_commands.items():
            if lang_code in languages:
                print(f"  Switch to {languages[lang_code]}:")
                for cmd in commands[:2]:  # Show first 2
                    print(f"    • \\\"{cmd}\\\"")
        
        # Show common commands in different languages
        print("\\n📝 Common Commands by Language:")
        common_cmds = assistant.multilingual_commands.get('common_commands', {})
        
        for category, lang_commands in common_cmds.items():
            print(f"\\n  {category.title()} Commands:")
            for lang_code, commands in lang_commands.items():
                if lang_code in languages:
                    print(f"    {languages[lang_code]}:")
                    for cmd in commands[:2]:  # Show first 2
                        print(f"      • \\\"{cmd}\\\"")
        
        print("\\n🎯 Voice Recognition Features:")
        print("  ✓ Automatic language detection")
        print("  ✓ Multi-language wake word support")
        print("  ✓ Context-aware language switching")
        print("  ✓ Translation between languages")
        print("  ✓ Native script support for Indian languages")
        
        print("\\n🤖 AI Integration Features:")
        print("  ✓ Language-aware intent analysis")
        print("  ✓ Responses in the detected language")
        print("  ✓ Cultural context understanding")
        print("  ✓ System command processing in any language")
        
        # Start interactive mode
        print("\\n" + "=" * 60)
        print("🚀 Ready to start interactive multilingual mode!")
        print("=" * 60)
        
        choice = input("\\nWould you like to start the voice assistant? (y/n): ").lower().strip()
        
        if choice in ['y', 'yes']:
            print("\\n🎤 Starting Multi-Language Voice Assistant...")
            print("You can now speak in any of the supported languages!")
            print("Press Ctrl+C to stop.\\n")
            
            # Start the assistant
            assistant.start()
        else:
            print("\\n👋 Demo completed! Thank you for exploring the Multi-Language Voice Assistant.")
            
            # Test shutdown message in different languages
            print("\\nTesting goodbye messages in different languages...")
            goodbye_langs = ['en-US', 'hi-IN', 'bn-IN', 'te-IN', 'ta-IN']
            for lang in goodbye_langs:
                if lang in languages:
                    goodbye_msg = assistant._get_localized_message('goodbye', lang)
                    print(f"  {languages[lang]}: {goodbye_msg}")
                    assistant.tts_engine.speak_immediately_multilingual(goodbye_msg, lang)
                    time.sleep(0.5)
        
        # Shutdown gracefully
        assistant.shutdown()
        
    except KeyboardInterrupt:
        print("\\n\\n🛑 Demo interrupted by user.")
        print("Goodbye! धन्यवाद! ধন্যবাদ! நன்றி! వందనలు! ಧನ್ಯವಾದಗಳು! നന്ദി! ਧੰਨਵਾਦ!")
    except Exception as e:
        print(f"\\n❌ Error during demo: {e}")
        logging.error(f"Demo error: {e}")

def interactive_language_test():
    """Interactive test for specific languages."""
    print("\\n🧪 Interactive Language Testing Mode")
    print("=" * 50)
    
    try:
        assistant = MultilingualAIVoiceAssistant()
        languages = assistant.get_supported_languages()
        
        while True:
            print("\\nAvailable languages:")
            lang_list = list(languages.items())
            for i, (code, name) in enumerate(lang_list, 1):
                print(f"  {i:2d}. {name} ({code})")
            
            print("  0. Exit")
            
            choice = input("\\nSelect a language to test (number): ").strip()
            
            if choice == '0':
                print("Exiting interactive test...")
                break
            
            try:
                index = int(choice) - 1
                if 0 <= index < len(lang_list):
                    lang_code, lang_name = lang_list[index]
                    
                    print(f"\\n🗣️ Testing {lang_name}...")
                    
                    # Switch to selected language
                    assistant.switch_language(lang_code)
                    
                    # Test TTS
                    test_msg = assistant._get_localized_message('ready', lang_code)
                    assistant.tts_engine.speak_immediately_multilingual(test_msg, lang_code)
                    
                    # Show wake words for this language
                    wake_words = assistant.voice_recognizer.wake_words.get(lang_code, [])
                    if wake_words:
                        print(f"Wake words for {lang_name}:")
                        for word in wake_words:
                            print(f"  • {word}")
                    
                    # Test microphone for this language
                    print(f"\\n🎤 Testing microphone for {lang_name}...")
                    print("Please say something in this language...")
                    
                    if assistant.voice_recognizer.test_microphone_multilingual():
                        print(f"✅ Microphone test passed for {lang_name}")
                    else:
                        print(f"❌ Microphone test failed for {lang_name}")
                    
                else:
                    print("❌ Invalid selection. Please try again.")
                    
            except ValueError:
                print("❌ Please enter a valid number.")
        
        assistant.shutdown()
        
    except Exception as e:
        print(f"❌ Error in interactive test: {e}")

def main():
    """Main demo function."""
    print("🌟 Welcome to the Multi-Language AI Voice Assistant Demo! 🌟")
    print()
    print("This demo showcases:")
    print("• Support for all major Indian languages")
    print("• English (USA) support")
    print("• Automatic language detection")
    print("• Voice recognition in multiple languages")
    print("• Text-to-speech in native scripts")
    print("• Intelligent language switching")
    print()
    
    try:
        while True:
            print("Demo Options:")
            print("1. Full Language Support Demo")
            print("2. Interactive Language Testing")
            print("3. Install Dependencies")
            print("4. Exit")
            
            choice = input("\\nSelect an option (1-4): ").strip()
            
            if choice == '1':
                demo_language_support()
            elif choice == '2':
                interactive_language_test()
            elif choice == '3':
                install_dependencies()
            elif choice == '4':
                print("\\n👋 Thank you for exploring the Multi-Language Voice Assistant!")
                print("Goodbye! धन्यवाद! ধন্যবাদ! நன்றி! వందనలు!")
                break
            else:
                print("❌ Invalid choice. Please select 1-4.")
    
    except KeyboardInterrupt:
        print("\\n\\nDemo terminated by user. Goodbye!")

def install_dependencies():
    """Install required dependencies for multilingual support."""
    print("\\n📦 Installing Multi-Language Dependencies...")
    print("=" * 50)
    
    import subprocess
    
    dependencies = [
        'langdetect>=1.0.9',
        'googletrans==4.0.0rc1',
        'textblob>=0.17.1'
    ]
    
    try:
        for dep in dependencies:
            print(f"Installing {dep}...")
            result = subprocess.run([
                sys.executable, '-m', 'pip', 'install', dep
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                print(f"✅ {dep} installed successfully")
            else:
                print(f"❌ Failed to install {dep}")
                print(f"Error: {result.stderr}")
        
        print("\\n🎉 Dependency installation completed!")
        print("You can now run the full multilingual demo.")
        
    except Exception as e:
        print(f"❌ Error installing dependencies: {e}")
        print("Please install manually using:")
        print("pip install langdetect googletrans==4.0.0rc1 textblob")

if __name__ == "__main__":
    main()
