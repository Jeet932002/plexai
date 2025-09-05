"""
OpenRouter Integration Module
Handles interaction with OpenRouter API for processing voice commands and generating responses.
"""

import requests
import os
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime
import json

class OpenRouterAssistant:
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the OpenRouter Assistant.
        
        Args:
            config: Configuration dictionary containing OpenRouter settings
        """
        self.config = config.get('openrouter', {})
        self.logger = logging.getLogger(__name__)
        
        # Set OpenRouter API key
        api_key = os.getenv('OPENROUTER_API_KEY')
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY environment variable not set")
        
        self.api_key = api_key
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
        
        # Configuration
        self.model = self.config.get('model', 'openai/gpt-3.5-turbo')
        self.max_tokens = self.config.get('max_tokens', 150)
        self.temperature = self.config.get('temperature', 0.7)
        self.system_prompt = self.config.get('system_prompt', 
            "You are a helpful AI voice assistant for a Windows PC.")
        
        # Conversation history
        self.conversation_history: List[Dict[str, str]] = []
        self.max_history_length = 10
        
        # Initialize system message
        self.conversation_history.append({
            "role": "system",
            "content": self.system_prompt
        })
        
        self.logger.info("OpenRouter Assistant initialized")
    
    def process_command(self, command: str, context: Optional[Dict] = None) -> str:
        """
        Process a voice command using OpenRouter and return a response.
        
        Args:
            command: The voice command to process
            context: Optional context information
            
        Returns:
            str: The AI-generated response
        """
        try:
            # Add user command to conversation history
            user_message = {
                "role": "user",
                "content": command
            }
            
            # Add context if provided
            if context:
                user_message["content"] += f"\n\nContext: {json.dumps(context, indent=2)}"
            
            self.conversation_history.append(user_message)
            
            # Ensure conversation history doesn't get too long
            self._trim_conversation_history()
            
            # Make API call to OpenRouter
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": self.model,
                "messages": self.conversation_history,
                "max_tokens": self.max_tokens,
                "temperature": self.temperature,
                "top_p": 1,
                "frequency_penalty": 0,
                "presence_penalty": 0
            }
            
            response = requests.post(self.base_url, headers=headers, json=data)
            response.raise_for_status()
            
            # Extract response text
            response_data = response.json()
            assistant_response = response_data['choices'][0]['message']['content'].strip()
            
            # Add assistant response to conversation history
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_response
            })
            
            self.logger.info(f"OpenRouter response generated for command: {command}")
            return assistant_response
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 429:
                error_msg = "I'm being rate limited. Please try again in a moment."
                self.logger.error("OpenRouter rate limit exceeded")
            elif e.response.status_code == 401:
                error_msg = "Authentication error with OpenRouter API."
                self.logger.error("OpenRouter authentication failed")
            elif e.response.status_code == 400:
                error_msg = "I encountered an error processing your request."
                self.logger.error(f"OpenRouter invalid request: {e}")
            else:
                error_msg = "I encountered an API error. Please try again."
                self.logger.error(f"OpenRouter API HTTP error: {e}")
            return error_msg
            
        except requests.exceptions.RequestException as e:
            error_msg = "I encountered a connection error. Please check your internet."
            self.logger.error(f"OpenRouter connection error: {e}")
            return error_msg
            
        except Exception as e:
            error_msg = "I encountered an unexpected error. Please try again."
            self.logger.error(f"OpenRouter API error: {e}")
            return error_msg
    
    def analyze_intent(self, command: str) -> Dict[str, Any]:
        """
        Analyze the intent of a command to determine the appropriate action.
        
        Args:
            command: The voice command to analyze
            
        Returns:
            Dict containing intent analysis
        """
        try:
            analysis_prompt = f"""
            Analyze this voice command and determine its intent and parameters:
            Command: "{command}"
            
            Respond with a JSON object containing:
            {{
                "intent": "category of the command (system, file, web, conversation, etc.)",
                "action": "specific action to take",
                "parameters": {{"key": "value pairs of extracted parameters"}},
                "confidence": "confidence score from 0.0 to 1.0",
                "requires_system_action": "true/false - whether this requires system commands"
            }}
            
            Common intents:
            - system: open/close apps, system info, shutdown, restart
            - file: file operations like open, create, delete, list
            - web: web searches, opening websites
            - media: Plex and media control (play, pause, next, search content)
            - plex: Plex Media Server specific commands
            - conversation: general chat, questions, help
            - time: time/date related queries
            - weather: weather information
            
            For Plex/Media commands, look for:
            - "plex", "open plex", "start plex", "activate plex"
            - "play", "pause", "stop", "resume"
            - "next", "previous", "skip"
            - "search [content]", "find [content]"
            - "volume up", "volume down", "mute"
            - "close plex", "quit plex"
            - Multi-language commands like "प्लेक्स खोलो", "chalao", "roko"
            """
            
            messages = [
                {"role": "system", "content": "You are an intent analysis assistant. Always respond with valid JSON."},
                {"role": "user", "content": analysis_prompt}
            ]
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": "openai/gpt-3.5-turbo",
                "messages": messages,
                "max_tokens": 200,
                "temperature": 0.3
            }
            
            response = requests.post(self.base_url, headers=headers, json=data)
            response.raise_for_status()
            
            # Parse JSON response
            response_data = response.json()
            result_text = response_data['choices'][0]['message']['content'].strip()
            
            # Remove any markdown formatting
            if result_text.startswith("```json"):
                result_text = result_text[7:-3].strip()
            elif result_text.startswith("```"):
                result_text = result_text[3:-3].strip()
            
            result = json.loads(result_text)
            
            self.logger.info(f"Intent analysis completed for: {command}")
            return result
            
        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse intent analysis JSON: {e}")
            return {
                "intent": "conversation",
                "action": "general_response",
                "parameters": {},
                "confidence": 0.5,
                "requires_system_action": False
            }
            
        except Exception as e:
            self.logger.error(f"Intent analysis failed: {e}")
            return {
                "intent": "conversation",
                "action": "general_response", 
                "parameters": {},
                "confidence": 0.5,
                "requires_system_action": False
            }
    
    def generate_system_command(self, intent_analysis: Dict[str, Any]) -> Optional[str]:
        """
        Generate appropriate system commands based on intent analysis.
        
        Args:
            intent_analysis: Result from analyze_intent()
            
        Returns:
            Optional[str]: System command to execute, or None if no command needed
        """
        if not intent_analysis.get('requires_system_action', False):
            return None
            
        intent = intent_analysis.get('intent')
        action = intent_analysis.get('action')
        parameters = intent_analysis.get('parameters', {})
        
        if intent == 'system':
            if action == 'open_application':
                app_name = parameters.get('application', '')
                if app_name:
                    return f'start "" "{app_name}"'
                    
            elif action == 'system_info':
                return 'systeminfo'
                
            elif action == 'shutdown':
                return 'shutdown /s /t 30'
                
            elif action == 'restart':
                return 'shutdown /r /t 30'
                
        elif intent == 'file':
            if action == 'list_files':
                directory = parameters.get('directory', '.')
                return f'dir "{directory}"'
                
            elif action == 'open_file':
                file_path = parameters.get('file_path', '')
                if file_path:
                    return f'start "" "{file_path}"'
        
        return None
    
    def _trim_conversation_history(self) -> None:
        """Trim conversation history to maintain performance."""
        if len(self.conversation_history) > self.max_history_length:
            # Keep system message and recent messages
            system_message = self.conversation_history[0]
            recent_messages = self.conversation_history[-(self.max_history_length-1):]
            self.conversation_history = [system_message] + recent_messages
    
    def clear_conversation_history(self) -> None:
        """Clear conversation history except system message."""
        self.conversation_history = [self.conversation_history[0]]
        self.logger.info("Conversation history cleared")
    
    def get_conversation_summary(self) -> str:
        """Get a summary of the current conversation."""
        if len(self.conversation_history) <= 1:
            return "No conversation history."
        
        user_messages = [msg for msg in self.conversation_history 
                        if msg['role'] == 'user']
        
        if not user_messages:
            return "No user messages in conversation."
        
        recent_commands = [msg['content'] for msg in user_messages[-3:]]
        return f"Recent commands: {', '.join(recent_commands)}"
    
    def test_connection(self) -> bool:
        """
        Test the connection to OpenRouter API.
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": "openai/gpt-3.5-turbo",
                "messages": [
                    {"role": "system", "content": "You are a test assistant."},
                    {"role": "user", "content": "Say 'Connection test successful'"}
                ],
                "max_tokens": 10
            }
            
            response = requests.post(self.base_url, headers=headers, json=data)
            response.raise_for_status()
            
            response_data = response.json()
            result = response_data['choices'][0]['message']['content'].strip()
            success = "successful" in result.lower()
            
            if success:
                self.logger.info("OpenRouter connection test passed")
            else:
                self.logger.warning("OpenRouter connection test questionable")
                
            return success
            
        except Exception as e:
            self.logger.error(f"OpenRouter connection test failed: {e}")
            return False


if __name__ == "__main__":
    # Test the OpenRouter integration module
    import yaml
    from dotenv import load_dotenv
    
    # Load environment variables
    load_dotenv()
    
    # Load configuration
    try:
        with open('../../config/config.yaml', 'r') as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        config = {
            'openrouter': {
                'model': 'openai/gpt-3.5-turbo',
                'max_tokens': 150,
                'temperature': 0.7
            }
        }
    
    # Setup logging
    logging.basicConfig(level=logging.INFO)
    
    # Test OpenRouter integration
    try:
        assistant = OpenRouterAssistant(config)
        
        print("Testing OpenRouter connection...")
        if assistant.test_connection():
            print("OpenRouter connection test passed!")
            
            # Test command processing
            test_command = "What time is it?"
            response = assistant.process_command(test_command)
            print(f"Test response: {response}")
        else:
            print("OpenRouter connection test failed!")
            
    except ValueError as e:
        print(f"Configuration error: {e}")
    except Exception as e:
        print(f"Test failed: {e}")
