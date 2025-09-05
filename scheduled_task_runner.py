#!/usr/bin/env python3
"""
Scheduled Task Runner for AI Voice Assistant
This script is executed by Windows Task Scheduler to run voice commands.
"""

import sys
import os
import logging
import json
from pathlib import Path
from datetime import datetime

# Add src directory to path
current_dir = Path(__file__).parent
src_dir = current_dir / 'src'
sys.path.insert(0, str(src_dir))

def setup_logging():
    """Setup logging for scheduled task execution"""
    log_dir = current_dir / 'logs'
    log_dir.mkdir(exist_ok=True)
    
    log_file = log_dir / 'scheduled_tasks.log'
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)

def execute_voice_command(command: str, logger):
    """Execute a voice command through the assistant"""
    try:
        # Import the required modules
        from modules.openai_integration import OpenRouterAssistant
        from modules.task_automation import AdvancedTaskAutomation
        from modules.command_processor import CommandProcessor
        
        # Load configuration
        config_file = current_dir / 'config' / 'config.yaml'
        if config_file.exists():
            import yaml
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)
        else:
            logger.warning("Config file not found, using defaults")
            config = {}
        
        logger.info(f"Executing scheduled command: {command}")
        
        # Initialize components
        openrouter_assistant = OpenRouterAssistant(config)
        task_automation = AdvancedTaskAutomation(config)
        command_processor = CommandProcessor(config)
        
        # Check if this is a workflow command
        workflow_name = task_automation.find_workflow_by_trigger(command)
        if workflow_name:
            logger.info(f"Found workflow: {workflow_name}")
            result = task_automation.execute_workflow(workflow_name)
            if result["success"]:
                logger.info(f"Workflow '{workflow_name}' started successfully")
                return True, f"Workflow '{workflow_name}' executed"
            else:
                logger.error(f"Workflow execution failed: {result['error']}")
                return False, result["error"]
        
        # Otherwise, process as regular command
        intent_analysis = openrouter_assistant.analyze_intent(command)
        logger.info(f"Intent analysis: {intent_analysis}")
        
        if intent_analysis.get('requires_system_action', False):
            success, result = command_processor.execute_command(intent_analysis)
            if success:
                logger.info(f"Command executed successfully: {result}")
                return True, result
            else:
                logger.error(f"Command execution failed: {result}")
                return False, result
        else:
            # Generate AI response (but don't speak it for scheduled tasks)
            response = openrouter_assistant.process_command(command)
            logger.info(f"AI response generated: {response}")
            return True, response
    
    except Exception as e:
        logger.error(f"Error executing command '{command}': {e}")
        return False, str(e)

def main():
    """Main entry point for scheduled task runner"""
    logger = setup_logging()
    
    if len(sys.argv) < 2:
        logger.error("No command provided")
        print("Usage: python scheduled_task_runner.py <command>")
        sys.exit(1)
    
    # Get the command from command line arguments
    command = sys.argv[1]
    
    logger.info(f"Scheduled task runner started for command: {command}")
    
    try:
        # Change to assistant directory
        os.chdir(current_dir)
        
        # Execute the command
        success, result = execute_voice_command(command, logger)
        
        # Log the result
        execution_record = {
            "timestamp": datetime.now().isoformat(),
            "command": command,
            "success": success,
            "result": result
        }
        
        # Save execution record
        records_dir = current_dir / 'logs' / 'scheduled_executions'
        records_dir.mkdir(parents=True, exist_ok=True)
        
        record_file = records_dir / f"execution_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(record_file, 'w') as f:
            json.dump(execution_record, f, indent=2)
        
        if success:
            logger.info(f"Scheduled task completed successfully: {result}")
            print(f"SUCCESS: {result}")
            sys.exit(0)
        else:
            logger.error(f"Scheduled task failed: {result}")
            print(f"ERROR: {result}")
            sys.exit(1)
    
    except Exception as e:
        logger.error(f"Fatal error in scheduled task runner: {e}")
        print(f"FATAL ERROR: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
