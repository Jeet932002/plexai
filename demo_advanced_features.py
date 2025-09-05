#!/usr/bin/env python3
"""
Advanced Features Demo for AI Voice Assistant
Demonstrates the advanced task automation, scheduling, and AI planning capabilities.
"""

import sys
import os
import time
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def demo_task_automation():
    """Demo task automation features"""
    print("\n" + "="*60)
    print("TASK AUTOMATION DEMO")
    print("="*60)
    
    try:
        from modules.task_automation import AdvancedTaskAutomation
        
        # Initialize with basic config
        config = {
            'task_automation': {
                'max_concurrent_tasks': 3,
                'enable_advanced_features': True
            }
        }
        
        automation = AdvancedTaskAutomation(config)
        
        # Show available workflows
        print("\n1. Available Workflows:")
        status = automation.get_workflow_status()
        for name, info in status['workflows'].items():
            print(f"   - {name}: {info['description']}")
            print(f"     Steps: {info['steps']}, Executed: {info['execution_count']} times")
        
        # Test workflow trigger matching
        print("\n2. Testing Workflow Trigger Matching:")
        test_phrases = [
            "run system maintenance",
            "backup my files", 
            "set up development environment",
            "clean up my computer"
        ]
        
        for phrase in test_phrases:
            workflow = automation.find_workflow_by_trigger(phrase)
            if workflow:
                print(f"   '{phrase}' -> Workflow: {workflow}")
            else:
                print(f"   '{phrase}' -> No workflow found")
        
        # Execute a sample workflow (system maintenance)
        print("\n3. Executing Sample Workflow:")
        print("   Starting system maintenance workflow...")
        result = automation.execute_workflow('system_maintenance')
        if result['success']:
            print(f"   ✓ Workflow started: {result['message']}")
            
            # Wait a bit and check status
            time.sleep(2)
            status = automation.get_workflow_status()
            print(f"   Active tasks: {status['active_tasks']}")
        else:
            print(f"   ✗ Failed: {result['error']}")
        
        return True
        
    except Exception as e:
        print(f"   Error in task automation demo: {e}")
        return False

def demo_task_scheduler():
    """Demo task scheduler features"""
    print("\n" + "="*60)
    print("TASK SCHEDULER DEMO")
    print("="*60)
    
    try:
        from modules.task_scheduler import TaskScheduler
        
        config = {
            'task_scheduler': {
                'task_folder': 'AIVoiceAssistantDemo',
                'enable_scheduling': True
            }
        }
        
        scheduler = TaskScheduler(config)
        
        # Test natural language parsing
        print("\n1. Natural Language Schedule Parsing:")
        test_schedules = [
            "every day at 9 AM",
            "weekly on monday at 2 PM",
            "at startup",
            "daily at 6:00"
        ]
        
        for schedule_text in test_schedules:
            parsed = scheduler.parse_natural_schedule(schedule_text)
            print(f"   '{schedule_text}' ->")
            print(f"     Type: {parsed['schedule_type']}")
            print(f"     Time: {parsed['schedule_time']}")
            if parsed['days_of_week']:
                print(f"     Days: {parsed['days_of_week']}")
        
        # Create a demo scheduled task
        print("\n2. Creating Demo Scheduled Task:")
        result = scheduler.create_scheduled_task(
            task_name="DemoTask",
            command="run system maintenance", 
            schedule_type="once",
            description="Demo task for testing"
        )
        
        if result['success']:
            print(f"   ✓ Task created: {result['message']}")
        else:
            print(f"   ✗ Failed: {result['error']}")
        
        # List scheduled tasks
        print("\n3. Listing Scheduled Tasks:")
        result = scheduler.list_scheduled_tasks()
        if result['success']:
            if result['tasks']:
                for task in result['tasks']:
                    print(f"   - {task['name']}: {task['status']}")
            else:
                print("   No tasks found")
        else:
            print(f"   Error: {result['error']}")
        
        # Clean up demo task
        print("\n4. Cleaning Up Demo Task:")
        cleanup_result = scheduler.delete_scheduled_task("DemoTask")
        if cleanup_result['success']:
            print("   ✓ Demo task cleaned up")
        else:
            print(f"   Warning: {cleanup_result['error']}")
        
        return True
        
    except Exception as e:
        print(f"   Error in task scheduler demo: {e}")
        return False

def demo_ai_task_planner():
    """Demo AI task planner features"""
    print("\n" + "="*60)
    print("AI TASK PLANNER DEMO")
    print("="*60)
    
    try:
        from modules.ai_task_planner import AITaskPlanner
        
        config = {
            'ai_task_planner': {
                'max_steps': 20,
                'enable_smart_planning': True,
                'auto_create_workflows': True
            }
        }
        
        planner = AITaskPlanner(config)
        
        # Test task template matching
        print("\n1. Task Template Matching:")
        test_requests = [
            "optimize my computer performance",
            "backup important files",
            "set up coding environment",
            "check system security"
        ]
        
        for request in test_requests:
            plan = planner.analyze_complex_request(request)
            if plan['success']:
                print(f"   '{request}' ->")
                print(f"     Plan Type: {plan['plan_type']}")
                print(f"     Steps: {len(plan.get('steps', []))}")
                print(f"     Duration: {plan.get('estimated_duration', 0)}s")
        
        # Test workflow creation from plan
        print("\n2. Creating Workflow from Plan:")
        complex_request = "clean up my system and optimize performance"
        plan = planner.analyze_complex_request(complex_request)
        
        if plan['success']:
            workflow_result = planner.create_workflow_from_plan(plan, "OptimizationWorkflow")
            if workflow_result['success']:
                workflow_data = workflow_result['workflow_data']
                print(f"   ✓ Created workflow: {workflow_data['name']}")
                print(f"   Description: {workflow_data['description']}")
                print(f"   Steps: {len(workflow_data['steps'])}")
            else:
                print(f"   ✗ Failed to create workflow: {workflow_result['error']}")
        
        # Test task variations generation
        print("\n3. Generating Task Variations:")
        base_task = "run system maintenance"
        variations = planner.generate_task_variations(base_task)
        print(f"   Base task: '{base_task}'")
        print(f"   Generated {len(variations)} variations:")
        for i, variation in enumerate(variations[:5]):  # Show first 5
            print(f"     {i+1}. {variation}")
        if len(variations) > 5:
            print(f"     ... and {len(variations)-5} more")
        
        return True
        
    except Exception as e:
        print(f"   Error in AI task planner demo: {e}")
        return False

def demo_advanced_commands():
    """Demo advanced command processing"""
    print("\n" + "="*60)
    print("ADVANCED COMMAND PROCESSING DEMO")
    print("="*60)
    
    try:
        from modules.command_processor import CommandProcessor
        from modules.openai_integration import OpenRouterAssistant
        
        # Initialize with advanced config
        config = {
            'task_automation': {'enable_advanced_features': True},
            'task_scheduler': {'enable_scheduling': True},
            'ai_task_planner': {'enable_smart_planning': True},
            'openrouter': {
                'model': 'openai/gpt-3.5-turbo',
                'max_tokens': 150,
                'temperature': 0.7
            }
        }
        
        processor = CommandProcessor(config)
        
        # Mock OpenRouter assistant for demo (would use real one in practice)
        class MockOpenRouter:
            def analyze_intent(self, command):
                return {
                    'intent': 'automation',
                    'action': 'list_workflows', 
                    'parameters': {},
                    'confidence': 0.9,
                    'requires_system_action': True
                }
        
        mock_openrouter = MockOpenRouter()
        if hasattr(processor, 'set_openrouter_assistant'):
            processor.set_openrouter_assistant(mock_openrouter)
        
        print("\n1. Advanced Command Processing Features:")
        
        # Test automation commands
        automation_commands = [
            {'intent': 'automation', 'action': 'list_workflows', 'parameters': {}},
            {'intent': 'scheduling', 'action': 'list_scheduled_tasks', 'parameters': {}},
        ]
        
        for cmd in automation_commands:
            print(f"   Testing: {cmd['intent']} -> {cmd['action']}")
            try:
                success, result = processor.execute_command(cmd)
                status = "✓" if success else "✗"
                print(f"     {status} {result}")
            except Exception as e:
                print(f"     ✗ Error: {e}")
        
        print("\n2. Advanced Features Status:")
        if hasattr(processor, 'task_automation') and processor.task_automation:
            print("   ✓ Task Automation: Available")
        else:
            print("   ✗ Task Automation: Not available")
            
        if hasattr(processor, 'task_scheduler') and processor.task_scheduler:
            print("   ✓ Task Scheduler: Available")
        else:
            print("   ✗ Task Scheduler: Not available")
            
        if hasattr(processor, 'ai_task_planner') and processor.ai_task_planner:
            print("   ✓ AI Task Planner: Available")
        else:
            print("   ✗ AI Task Planner: Not available")
        
        return True
        
    except Exception as e:
        print(f"   Error in advanced commands demo: {e}")
        return False

def main():
    """Main demo function"""
    print("AI VOICE ASSISTANT - ADVANCED FEATURES DEMO")
    print("=" * 80)
    print("This demo showcases the advanced task automation capabilities")
    print("of the AI Voice Assistant including:")
    print("- Multi-step workflow automation")  
    print("- Windows Task Scheduler integration")
    print("- AI-powered task planning")
    print("- Advanced command processing")
    print()
    
    # Change to assistant directory
    os.chdir(Path(__file__).parent)
    
    demos = [
        ("Task Automation", demo_task_automation),
        ("Task Scheduler", demo_task_scheduler), 
        ("AI Task Planner", demo_ai_task_planner),
        ("Advanced Commands", demo_advanced_commands)
    ]
    
    results = []
    
    for name, demo_func in demos:
        try:
            print(f"\nRunning {name} Demo...")
            result = demo_func()
            results.append((name, result))
        except KeyboardInterrupt:
            print("\nDemo interrupted by user")
            break
        except Exception as e:
            print(f"Error running {name} demo: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*80)
    print("DEMO SUMMARY")
    print("="*80)
    
    for name, success in results:
        status = "✓ PASSED" if success else "✗ FAILED"
        print(f"{name:<25} {status}")
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    print(f"\nOverall: {passed}/{total} demos passed")
    
    if passed == total:
        print("\n🎉 All advanced features are working correctly!")
    else:
        print(f"\n⚠️  {total-passed} demo(s) failed. Check the output above for details.")

if __name__ == '__main__':
    main()
