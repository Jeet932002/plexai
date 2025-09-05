#!/usr/bin/env python3
"""
AI Voice Assistant Startup Script
Quick startup script for the voice assistant.
"""

import os
import sys
from pathlib import Path

# Add src directory to Python path
src_dir = Path(__file__).parent / 'src'
sys.path.insert(0, str(src_dir))

# Import and run the main application
from main import main

if __name__ == "__main__":
    # Change to project directory
    os.chdir(Path(__file__).parent)
    
    # Run the assistant
    main()
