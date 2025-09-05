"""
AI Voice Assistant Modules
Core modules for voice recognition, OpenRouter integration, text-to-speech, and command processing.
"""

from .voice_recognition import VoiceRecognizer
from .openai_integration import OpenRouterAssistant
from .text_to_speech import TextToSpeechEngine
from .command_processor import CommandProcessor

__all__ = [
    'VoiceRecognizer',
    'OpenRouterAssistant', 
    'TextToSpeechEngine',
    'CommandProcessor'
]

__version__ = '1.0.0'
