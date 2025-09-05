"""
Windows Task Scheduler Integration Module
Enables scheduling of voice commands and automated tasks through Windows Task Scheduler.
"""

import os
import sys
import xml.etree.ElementTree as ET
import subprocess
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from pathlib import Path
import json

class TaskScheduler:
    """Windows Task Scheduler integration for the AI Voice Assistant"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config.get('task_scheduler', {})
        self.logger = logging.getLogger(__name__)
        
        # Task scheduler settings
        self.task_folder = self.config.get('task_folder', 'AIVoiceAssistant')
        self.enable_scheduling = self.config.get('enable_scheduling', True)
        
        # Paths
        self.assistant_path = str(Path(__file__).parent.parent.parent)
        self.python_exe = sys.executable
        
        self.logger.info("Task Scheduler integration initialized")
    
    def create_scheduled_task(self, 
                             task_name: str,
                             command: str,
                             schedule_type: str = "daily",
                             schedule_time: str = "09:00",
                             days_of_week: Optional[List[str]] = None,
                             description: str = "") -> Dict[str, Any]:
        """
        Create a scheduled task in Windows Task Scheduler
        
        Args:
            task_name: Name of the task
            command: Voice command to execute
            schedule_type: Type of schedule (daily, weekly, monthly, once, startup, logon)
            schedule_time: Time to run (HH:MM format)
            days_of_week: Days for weekly schedule (Mon, Tue, Wed, Thu, Fri, Sat, Sun)
            description: Task description
        """
        try:
            # Create task XML definition
            task_xml = self._create_task_xml(
                task_name, command, schedule_type, schedule_time, days_of_week, description
            )
            
            # Save XML to temporary file
            temp_xml_path = Path.cwd() / "temp" / f"{task_name}.xml"
            temp_xml_path.parent.mkdir(exist_ok=True)
            
            with open(temp_xml_path, 'w', encoding='utf-8') as f:
                f.write(task_xml)
            
            # Create the task using schtasks command
            task_path = f"\\{self.task_folder}\\{task_name}"
            
            # Create task folder if it doesn't exist
            subprocess.run(
                f'schtasks /create /tn "\\{self.task_folder}" /f /tr "echo dummy"',
                shell=True,
                capture_output=True
            )
            
            # Create the actual task
            result = subprocess.run(
                f'schtasks /create /xml "{temp_xml_path}" /tn "{task_path}"',
                shell=True,
                capture_output=True,
                text=True
            )
            
            # Clean up temp file
            try:
                temp_xml_path.unlink()
            except:
                pass
            
            if result.returncode == 0:
                self.logger.info(f"Created scheduled task: {task_name}")
                return {
                    "success": True,
                    "task_name": task_name,
                    "message": f"Task '{task_name}' created successfully"
                }
            else:
                error_msg = result.stderr or result.stdout
                self.logger.error(f"Failed to create task {task_name}: {error_msg}")
                return {
                    "success": False,
                    "error": f"Failed to create task: {error_msg}"
                }
        
        except Exception as e:
            self.logger.error(f"Error creating scheduled task {task_name}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _create_task_xml(self, 
                        task_name: str,
                        command: str,
                        schedule_type: str,
                        schedule_time: str,
                        days_of_week: Optional[List[str]],
                        description: str) -> str:
        """Create XML definition for scheduled task"""
        
        # Parse schedule time
        hour, minute = schedule_time.split(':')
        
        # Create XML structure
        task_xml = f'''<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.2" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Date>{datetime.now().isoformat()}</Date>
    <Author>AI Voice Assistant</Author>
    <Description>{description or f"Execute voice command: {command}"}</Description>
  </RegistrationInfo>
  <Triggers>'''
        
        # Add trigger based on schedule type
        if schedule_type == "daily":
            task_xml += f'''
    <CalendarTrigger>
      <StartBoundary>{datetime.now().strftime("%Y-%m-%d")}T{schedule_time}:00</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByDay>
        <DaysInterval>1</DaysInterval>
      </ScheduleByDay>
    </CalendarTrigger>'''
        
        elif schedule_type == "weekly":
            days_mask = self._get_days_of_week_mask(days_of_week or ['Mon'])
            task_xml += f'''
    <CalendarTrigger>
      <StartBoundary>{datetime.now().strftime("%Y-%m-%d")}T{schedule_time}:00</StartBoundary>
      <Enabled>true</Enabled>
      <ScheduleByWeek>
        <DaysOfWeek>{days_mask}</DaysOfWeek>
        <WeeksInterval>1</WeeksInterval>
      </ScheduleByWeek>
    </CalendarTrigger>'''
        
        elif schedule_type == "startup":
            task_xml += '''
    <BootTrigger>
      <Enabled>true</Enabled>
    </BootTrigger>'''
        
        elif schedule_type == "logon":
            task_xml += '''
    <LogonTrigger>
      <Enabled>true</Enabled>
    </LogonTrigger>'''
        
        elif schedule_type == "once":
            run_date = datetime.now() + timedelta(minutes=1)  # Run 1 minute from now
            task_xml += f'''
    <TimeTrigger>
      <StartBoundary>{run_date.isoformat()}</StartBoundary>
      <Enabled>true</Enabled>
    </TimeTrigger>'''
        
        # Complete the XML
        script_path = Path(self.assistant_path) / "scheduled_task_runner.py"
        task_xml += f'''
  </Triggers>
  <Principals>
    <Principal id="Author">
      <LogonType>InteractiveToken</LogonType>
      <RunLevel>LeastPrivilege</RunLevel>
    </Principal>
  </Principals>
  <Settings>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <AllowHardTerminate>true</AllowHardTerminate>
    <StartWhenAvailable>true</StartWhenAvailable>
    <RunOnlyIfNetworkAvailable>false</RunOnlyIfNetworkAvailable>
    <AllowStartOnDemand>true</AllowStartOnDemand>
    <Enabled>true</Enabled>
    <Hidden>false</Hidden>
    <RunOnlyIfIdle>false</RunOnlyIfIdle>
    <WakeToRun>false</WakeToRun>
    <ExecutionTimeLimit>PT1H</ExecutionTimeLimit>
    <Priority>7</Priority>
  </Settings>
  <Actions Context="Author">
    <Exec>
      <Command>"{self.python_exe}"</Command>
      <Arguments>"{script_path}" "{command}"</Arguments>
      <WorkingDirectory>{self.assistant_path}</WorkingDirectory>
    </Exec>
  </Actions>
</Task>'''
        
        return task_xml
    
    def _get_days_of_week_mask(self, days_of_week: List[str]) -> str:
        """Convert day names to Windows Task Scheduler days mask"""
        day_mapping = {
            'Sun': 'Sunday',
            'Mon': 'Monday',
            'Tue': 'Tuesday',
            'Wed': 'Wednesday',
            'Thu': 'Thursday',
            'Fri': 'Friday',
            'Sat': 'Saturday'
        }
        
        mapped_days = []
        for day in days_of_week:
            if day in day_mapping:
                mapped_days.append(day_mapping[day])
        
        return ' '.join(mapped_days) if mapped_days else 'Monday'
    
    def delete_scheduled_task(self, task_name: str) -> Dict[str, Any]:
        """Delete a scheduled task"""
        try:
            task_path = f"\\{self.task_folder}\\{task_name}"
            
            result = subprocess.run(
                f'schtasks /delete /tn "{task_path}" /f',
                shell=True,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                self.logger.info(f"Deleted scheduled task: {task_name}")
                return {
                    "success": True,
                    "message": f"Task '{task_name}' deleted successfully"
                }
            else:
                error_msg = result.stderr or result.stdout
                return {
                    "success": False,
                    "error": f"Failed to delete task: {error_msg}"
                }
        
        except Exception as e:
            self.logger.error(f"Error deleting scheduled task {task_name}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def list_scheduled_tasks(self) -> Dict[str, Any]:
        """List all AI Voice Assistant scheduled tasks"""
        try:
            result = subprocess.run(
                f'schtasks /query /fo csv /tn "\\{self.task_folder}\\*"',
                shell=True,
                capture_output=True,
                text=True
            )
            
            tasks = []
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                if len(lines) > 1:  # Skip header
                    for line in lines[1:]:
                        parts = line.strip('"').split('","')
                        if len(parts) >= 4:
                            task_name = parts[0].split('\\')[-1]  # Get just the task name
                            tasks.append({
                                "name": task_name,
                                "next_run": parts[1],
                                "status": parts[2],
                                "last_result": parts[3]
                            })
            
            return {
                "success": True,
                "tasks": tasks,
                "count": len(tasks)
            }
        
        except Exception as e:
            self.logger.error(f"Error listing scheduled tasks: {e}")
            return {
                "success": False,
                "error": str(e),
                "tasks": []
            }
    
    def run_scheduled_task(self, task_name: str) -> Dict[str, Any]:
        """Manually run a scheduled task"""
        try:
            task_path = f"\\{self.task_folder}\\{task_name}"
            
            result = subprocess.run(
                f'schtasks /run /tn "{task_path}"',
                shell=True,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                self.logger.info(f"Started scheduled task: {task_name}")
                return {
                    "success": True,
                    "message": f"Task '{task_name}' started successfully"
                }
            else:
                error_msg = result.stderr or result.stdout
                return {
                    "success": False,
                    "error": f"Failed to run task: {error_msg}"
                }
        
        except Exception as e:
            self.logger.error(f"Error running scheduled task {task_name}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def enable_disable_task(self, task_name: str, enable: bool) -> Dict[str, Any]:
        """Enable or disable a scheduled task"""
        try:
            task_path = f"\\{self.task_folder}\\{task_name}"
            action = "enable" if enable else "disable"
            
            result = subprocess.run(
                f'schtasks /change /tn "{task_path}" /{action}',
                shell=True,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                status = "enabled" if enable else "disabled"
                self.logger.info(f"Task {task_name} {status}")
                return {
                    "success": True,
                    "message": f"Task '{task_name}' {status} successfully"
                }
            else:
                error_msg = result.stderr or result.stdout
                return {
                    "success": False,
                    "error": f"Failed to {action} task: {error_msg}"
                }
        
        except Exception as e:
            self.logger.error(f"Error {action}ing scheduled task {task_name}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_quick_schedule_commands(self) -> Dict[str, Any]:
        """Create some useful quick schedule commands"""
        quick_tasks = [
            {
                "name": "DailySystemCheck",
                "command": "run system maintenance",
                "schedule_type": "daily",
                "schedule_time": "02:00",
                "description": "Daily system maintenance and cleanup"
            },
            {
                "name": "WeeklyBackup",
                "command": "backup my files",
                "schedule_type": "weekly",
                "schedule_time": "03:00",
                "days_of_week": ["Sun"],
                "description": "Weekly backup of important files"
            },
            {
                "name": "StartupDevelopment",
                "command": "set up development",
                "schedule_type": "startup",
                "description": "Set up development environment on startup"
            }
        ]
        
        created_tasks = []
        failed_tasks = []
        
        for task in quick_tasks:
            result = self.create_scheduled_task(
                task_name=task["name"],
                command=task["command"],
                schedule_type=task["schedule_type"],
                schedule_time=task.get("schedule_time", "09:00"),
                days_of_week=task.get("days_of_week"),
                description=task["description"]
            )
            
            if result["success"]:
                created_tasks.append(task["name"])
            else:
                failed_tasks.append({
                    "name": task["name"],
                    "error": result["error"]
                })
        
        return {
            "success": True,
            "created_tasks": created_tasks,
            "failed_tasks": failed_tasks,
            "message": f"Created {len(created_tasks)} quick schedule tasks"
        }
    
    def parse_natural_schedule(self, schedule_text: str) -> Dict[str, Any]:
        """Parse natural language schedule into task parameters"""
        schedule_text = schedule_text.lower().strip()
        
        # Default values
        schedule_type = "once"
        schedule_time = "09:00"
        days_of_week = None
        
        # Parse schedule type
        if any(word in schedule_text for word in ["daily", "every day", "each day"]):
            schedule_type = "daily"
        elif any(word in schedule_text for word in ["weekly", "every week", "each week"]):
            schedule_type = "weekly"
            # Parse days of week
            day_keywords = {
                "monday": "Mon", "tuesday": "Tue", "wednesday": "Wed",
                "thursday": "Thu", "friday": "Fri", "saturday": "Sat", "sunday": "Sun",
                "mon": "Mon", "tue": "Tue", "wed": "Wed",
                "thu": "Thu", "fri": "Fri", "sat": "Sat", "sun": "Sun"
            }
            days_of_week = []
            for word, day_code in day_keywords.items():
                if word in schedule_text:
                    days_of_week.append(day_code)
            
            if not days_of_week:
                days_of_week = ["Mon"]  # Default to Monday
        
        elif any(word in schedule_text for word in ["startup", "boot", "start"]):
            schedule_type = "startup"
        elif any(word in schedule_text for word in ["login", "logon", "sign in"]):
            schedule_type = "logon"
        
        # Parse time
        import re
        time_patterns = [
            r'(\d{1,2}):(\d{2})\s*(am|pm)?',
            r'(\d{1,2})\s*(am|pm)',
            r'at\s*(\d{1,2}):(\d{2})',
            r'at\s*(\d{1,2})\s*(am|pm)'
        ]
        
        for pattern in time_patterns:
            match = re.search(pattern, schedule_text)
            if match:
                hour = int(match.group(1))
                minute = int(match.group(2)) if len(match.groups()) >= 2 and match.group(2) else 0
                
                # Handle AM/PM
                if len(match.groups()) >= 3 and match.group(3):
                    if match.group(3).lower() == 'pm' and hour != 12:
                        hour += 12
                    elif match.group(3).lower() == 'am' and hour == 12:
                        hour = 0
                
                schedule_time = f"{hour:02d}:{minute:02d}"
                break
        
        return {
            "schedule_type": schedule_type,
            "schedule_time": schedule_time,
            "days_of_week": days_of_week
        }
    
    def create_task_from_natural_language(self, 
                                        task_name: str,
                                        command: str,
                                        schedule_description: str) -> Dict[str, Any]:
        """Create a scheduled task from natural language description"""
        try:
            schedule_params = self.parse_natural_schedule(schedule_description)
            
            return self.create_scheduled_task(
                task_name=task_name,
                command=command,
                schedule_type=schedule_params["schedule_type"],
                schedule_time=schedule_params["schedule_time"],
                days_of_week=schedule_params["days_of_week"],
                description=f"Scheduled via voice: {schedule_description}"
            )
        
        except Exception as e:
            self.logger.error(f"Error creating task from natural language: {e}")
            return {
                "success": False,
                "error": str(e)
            }
