# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

This is an AI Voice Assistant for Windows that combines speech recognition, OpenRouter integration, text-to-speech, and system command execution. The assistant listens for a wake word, processes voice commands through OpenRouter, and executes appropriate system actions or provides conversational responses.

## Architecture

The project follows a modular architecture with clear separation of concerns:

### Core Components
- **Main Application** (`src/main.py`): Central orchestrator that integrates all modules
- **Voice Recognition** (`src/modules/voice_recognition.py`): Handles speech-to-text using Google Speech Recognition
- **OpenRouter Integration** (`src/modules/openai_integration.py`): Processes commands and generates responses using OpenRouter API
- **Text-to-Speech** (`src/modules/text_to_speech.py`): Converts text responses to speech using Windows SAPI5
- **Command Processor** (`src/modules/command_processor.py`): Executes system commands, file operations, and web actions

### Key Architectural Patterns
- **Event-driven design**: Main loop listens for wake word detection, then processes commands
- **Threaded TTS**: Speech output uses a separate thread with priority queuing
- **Configuration-driven**: All settings centralized in `config/config.yaml`
- **Safety-first**: Built-in safe mode prevents destructive operations by default
- **Modular design**: Each component can be tested and developed independently

### Data Flow
1. Voice Recognition listens for wake word ("hey assistant")
2. Upon detection, captures voice command
3. OpenRouter analyzes intent and determines if system action is required
4. Command Processor executes system actions OR OpenRouter generates conversational response
5. Text-to-Speech announces the result

## Common Development Commands

### Environment Setup
```powershell path=null start=null
# Create and activate virtual environment
python -m venv venv
.\\venv\\Scripts\\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Set up environment file
Copy-Item .env.template .env
# Edit .env to add your OPENROUTER_API_KEY
```

### Running the Application
```powershell path=null start=null
# Quick start using startup script
python start_assistant.py

# Or run main module directly
python src/main.py
```

### Testing Individual Components
```powershell path=null start=null
# Test voice recognition
python src/modules/voice_recognition.py

# Test text-to-speech
python src/modules/text_to_speech.py

# Test OpenRouter integration
python src/modules/openai_integration.py

# Test command processor
python src/modules/command_processor.py
```

### Configuration Management
- Edit `config/config.yaml` to modify voice settings, OpenRouter parameters, and safety settings
- Environment variables in `.env` override config file settings
- Logs are written to `logs/assistant.log` by default

## Development Guidelines

### Windows-Specific Considerations
- Uses Windows SAPI5 for text-to-speech
- Command processor includes Windows-specific application paths
- Requires `pywin32` for Windows system integration
- PowerShell is the expected shell environment

### OpenRouter Integration
- All API calls include proper error handling for rate limits and authentication
- Intent analysis uses structured JSON responses for reliable parsing
- Conversation history is maintained but trimmed to prevent token limits
- Uses `openai/gpt-3.5-turbo` by default but configurable via OpenRouter
- Supports multiple AI models through OpenRouter's unified API

### Safety and Security
- Safe mode is enabled by default to prevent destructive operations
- Restricted commands list prevents dangerous system operations
- API keys should never be committed to version control
- All user inputs are validated before system command execution

### Voice Processing
- Supports wake word detection with configurable sensitivity
- Google Speech Recognition used for STT (requires internet)
- Microphone calibration happens automatically
- Timeout handling prevents indefinite listening

### Pricing Context
When working with pricing-related features, ensure that:
- Prices depend on multiple factors including quantity, requirements, location, and material prices
- Prices are displayed according to the visitor's location (e.g., INR for visitors from India)

## Project Structure
```
ai-voice-assistant/
├── src/
│   ├── main.py              # Main application entry point
│   └── modules/             # Core functionality modules
│       ├── voice_recognition.py
│       ├── openai_integration.py
│       ├── text_to_speech.py
│       └── command_processor.py
├── config/
│   └── config.yaml          # Configuration settings
├── start_assistant.py       # Quick startup script
├── requirements.txt         # Python dependencies
├── .env.template           # Environment variables template
└── logs/                   # Application logs
```

## Important Notes
- Requires Python 3.10+ and Windows 10/11
- OpenRouter API key is required for functionality
- Microphone access is required for voice recognition
- Some system commands may require administrator privileges
- The assistant maintains conversation context across interactions

<citations>
<document>
    <document_type>RULE</document_type>
    <document_id>QZ5aFBPuHn7Nq1lTOs9koS</document_id>
</document>
<document>
    <document_type>RULE</document_type>
    <document_id>ZyI2Jwn7QQ2dmfFlga37vG</document_id>
</document>
</citations>
