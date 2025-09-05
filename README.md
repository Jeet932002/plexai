# AI Voice Assistant for Windows

An advanced AI voice assistant for your PC with OpenAI integration. It listens for a wake word, understands commands, executes system actions safely, and speaks back responses.

## Features
- Wake word detection and voice command recognition
- OpenAI-powered intent analysis and conversational responses
- Safe execution of system, file, and web commands
- Text-to-speech responses using Windows SAPI5
- Modular architecture and configurable settings

## Requirements
- Windows 10/11
- Python 3.10+
- Microphone and speakers

## Setup
1. Open PowerShell and navigate to the project directory:
   ```powershell path=null start=null
   cd C:\Users\jeet8\ai-voice-assistant
   ```

2. Create and activate a virtual environment:
   ```powershell path=null start=null
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Install dependencies:
   ```powershell path=null start=null
   pip install -r requirements.txt
   ```

4. Create a .env file from the template and set your OpenAI API key:
   ```powershell path=null start=null
   Copy-Item .env.template .env
   # Then edit .env to add your OPENAI_API_KEY
   ```

5. Run the assistant:
   ```powershell path=null start=null
   python .\start_assistant.py
   ```

## Usage
- Say the wake word (default: "hey assistant") then speak your command.
- Examples:
  - "open notepad"
  - "what time is it"
  - "search web for latest news"

## Safety
- Safe mode is enabled by default to prevent destructive actions (shutdown, delete files, etc.).
- You can configure safety in config/config.yaml.

## Configuration
- Edit config/config.yaml to adjust:
  - Voice recognition thresholds
  - TTS voice, rate, volume
  - OpenAI model and parameters
  - Safety settings and restricted commands

## Development
- Main entry point: src/main.py
- Modules:
  - src/modules/voice_recognition.py
  - src/modules/openai_integration.py
  - src/modules/text_to_speech.py
  - src/modules/command_processor.py

## Notes
- Some features (e.g., volume control) may require additional tools or admin privileges.
- For best STT accuracy, ensure a quiet environment and a working microphone.

## License
MIT
