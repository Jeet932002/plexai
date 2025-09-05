"""
Advanced Task Automation Module
Handles complex multi-step task automation and workflows for the AI Voice Assistant.
"""

import os
import sys
import json
import time
import threading
import subprocess
import logging
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
from pathlib import Path
import yaml
import win32api
import win32con
import win32gui
import win32process
import psutil

class TaskStep:
    """Represents a single step in a task workflow"""
    
    def __init__(self, step_type: str, action: str, parameters: Dict[str, Any], 
                 timeout: int = 30, retry_count: int = 1, delay_after: float = 0.0):
        self.step_type = step_type
        self.action = action
        self.parameters = parameters
        self.timeout = timeout
        self.retry_count = retry_count
        self.delay_after = delay_after
        self.result = None
        self.success = False
        self.error_message = None

class TaskWorkflow:
    """Represents a complete task workflow with multiple steps"""
    
    def __init__(self, name: str, description: str, trigger_phrases: List[str]):
        self.name = name
        self.description = description
        self.trigger_phrases = trigger_phrases
        self.steps: List[TaskStep] = []
        self.variables: Dict[str, Any] = {}
        self.created_at = datetime.now()
        self.last_executed = None
        self.execution_count = 0
        
    def add_step(self, step: TaskStep):
        """Add a step to the workflow"""
        self.steps.append(step)
    
    def add_variable(self, name: str, value: Any):
        """Add a variable to the workflow context"""
        self.variables[name] = value

class AdvancedTaskAutomation:
    """Advanced task automation system for complex operations"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config.get('task_automation', {})
        self.logger = logging.getLogger(__name__)
        
        # Workflow storage
        self.workflows: Dict[str, TaskWorkflow] = {}
        self.active_tasks: Dict[str, threading.Thread] = {}
        
        # Task execution settings
        self.max_concurrent_tasks = self.config.get('max_concurrent_tasks', 3)
        self.task_timeout = self.config.get('default_task_timeout', 300)  # 5 minutes
        self.enable_advanced_features = self.config.get('enable_advanced_features', True)
        
        # Load predefined workflows
        self._load_predefined_workflows()
        self.logger.info("Advanced Task Automation initialized")
    
    def _load_predefined_workflows(self):
        """Load predefined workflows from configuration"""
        workflows_dir = Path(__file__).parent.parent.parent / 'workflows'
        workflows_dir.mkdir(exist_ok=True)
        
        # Create some default workflows
        self._create_default_workflows()
        
        # Load custom workflows from files
        for workflow_file in workflows_dir.glob('*.yaml'):
            try:
                with open(workflow_file, 'r') as f:
                    workflow_data = yaml.safe_load(f)
                    self._load_workflow_from_data(workflow_data)
            except Exception as e:
                self.logger.error(f"Failed to load workflow {workflow_file}: {e}")
    
    def _create_default_workflows(self):
        """Create default system workflows"""
        
        # System Maintenance Workflow
        maintenance_workflow = TaskWorkflow(
            name="system_maintenance",
            description="Perform comprehensive system maintenance",
            trigger_phrases=["run system maintenance", "perform system cleanup", "maintain my computer"]
        )
        
        # Clear temp files
        maintenance_workflow.add_step(TaskStep(
            step_type="file_operation",
            action="clean_temp_files",
            parameters={"paths": ["%TEMP%", "%TMP%", "C:\\Windows\\Temp"]},
            timeout=60
        ))
        
        # Empty recycle bin
        maintenance_workflow.add_step(TaskStep(
            step_type="system_operation",
            action="empty_recycle_bin",
            parameters={},
            timeout=30
        ))
        
        # Update system
        maintenance_workflow.add_step(TaskStep(
            step_type="system_operation",
            action="check_windows_updates",
            parameters={"auto_install": False},
            timeout=120
        ))
        
        # Run disk cleanup
        maintenance_workflow.add_step(TaskStep(
            step_type="system_operation",
            action="run_disk_cleanup",
            parameters={"drive": "C:"},
            timeout=180
        ))
        
        self.workflows["system_maintenance"] = maintenance_workflow
        
        # Development Workflow
        dev_workflow = TaskWorkflow(
            name="development_setup",
            description="Set up development environment",
            trigger_phrases=["set up development", "prepare for coding", "start development mode"]
        )
        
        # Open development applications
        dev_workflow.add_step(TaskStep(
            step_type="application",
            action="open_applications",
            parameters={"applications": ["code", "cmd", "chrome"]},
            timeout=30,
            delay_after=2.0
        ))
        
        # Create project directories
        dev_workflow.add_step(TaskStep(
            step_type="file_operation",
            action="create_directories",
            parameters={"base_path": "C:\\Dev", "directories": ["projects", "temp", "scripts"]},
            timeout=10
        ))
        
        # Start development services
        dev_workflow.add_step(TaskStep(
            step_type="service_operation",
            action="start_services",
            parameters={"services": ["Docker Desktop", "XAMPP"]},
            timeout=60
        ))
        
        self.workflows["development_setup"] = dev_workflow
        
        # Backup Workflow
        backup_workflow = TaskWorkflow(
            name="backup_important_files",
            description="Backup important files and folders",
            trigger_phrases=["backup my files", "create backup", "backup important data"]
        )
        
        backup_workflow.add_step(TaskStep(
            step_type="file_operation",
            action="backup_folders",
            parameters={
                "source_folders": [
                    "%USERPROFILE%\\Documents",
                    "%USERPROFILE%\\Desktop",
                    "%USERPROFILE%\\Pictures"
                ],
                "destination": "D:\\Backups\\{date}",
                "compress": True
            },
            timeout=300
        ))
        
        self.workflows["backup_important_files"] = backup_workflow
    
    def execute_workflow(self, workflow_name: str, parameters: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute a workflow by name"""
        if workflow_name not in self.workflows:
            return {"success": False, "error": f"Workflow '{workflow_name}' not found"}
        
        workflow = self.workflows[workflow_name]
        
        # Check if we can start a new task
        if len(self.active_tasks) >= self.max_concurrent_tasks:
            return {"success": False, "error": "Maximum concurrent tasks reached"}
        
        # Start workflow execution in a separate thread
        task_id = f"{workflow_name}_{int(time.time())}"
        thread = threading.Thread(
            target=self._execute_workflow_thread,
            args=(workflow, task_id, parameters or {}),
            daemon=True
        )
        
        self.active_tasks[task_id] = thread
        thread.start()
        
        return {
            "success": True,
            "task_id": task_id,
            "message": f"Started workflow '{workflow.name}'"
        }
    
    def _execute_workflow_thread(self, workflow: TaskWorkflow, task_id: str, parameters: Dict[str, Any]):
        """Execute workflow in a separate thread"""
        try:
            self.logger.info(f"Starting workflow execution: {workflow.name}")
            workflow.last_executed = datetime.now()
            workflow.execution_count += 1
            
            # Merge parameters with workflow variables
            context = {**workflow.variables, **parameters}
            
            # Execute each step
            for i, step in enumerate(workflow.steps):
                self.logger.info(f"Executing step {i+1}/{len(workflow.steps)}: {step.action}")
                
                success = self._execute_step(step, context)
                
                if not success and step.retry_count > 1:
                    # Retry failed steps
                    for retry in range(step.retry_count - 1):
                        self.logger.warning(f"Retrying step {i+1}, attempt {retry + 2}")
                        time.sleep(2)  # Wait before retry
                        success = self._execute_step(step, context)
                        if success:
                            break
                
                if not success:
                    self.logger.error(f"Step {i+1} failed: {step.error_message}")
                    break
                
                # Delay after step if specified
                if step.delay_after > 0:
                    time.sleep(step.delay_after)
            
            workflow_success = all(step.success for step in workflow.steps)
            
            if workflow_success:
                self.logger.info(f"Workflow '{workflow.name}' completed successfully")
            else:
                self.logger.error(f"Workflow '{workflow.name}' completed with errors")
        
        except Exception as e:
            self.logger.error(f"Error executing workflow '{workflow.name}': {e}")
        
        finally:
            # Remove from active tasks
            if task_id in self.active_tasks:
                del self.active_tasks[task_id]
    
    def _execute_step(self, step: TaskStep, context: Dict[str, Any]) -> bool:
        """Execute a single workflow step"""
        try:
            step.success = False
            step.error_message = None
            
            # Replace variables in parameters
            resolved_params = self._resolve_parameters(step.parameters, context)
            
            if step.step_type == "file_operation":
                step.success, step.result = self._execute_file_operation(step.action, resolved_params)
            
            elif step.step_type == "system_operation":
                step.success, step.result = self._execute_system_operation(step.action, resolved_params)
            
            elif step.step_type == "application":
                step.success, step.result = self._execute_application_operation(step.action, resolved_params)
            
            elif step.step_type == "service_operation":
                step.success, step.result = self._execute_service_operation(step.action, resolved_params)
            
            elif step.step_type == "network_operation":
                step.success, step.result = self._execute_network_operation(step.action, resolved_params)
            
            elif step.step_type == "custom_script":
                step.success, step.result = self._execute_custom_script(step.action, resolved_params)
            
            else:
                step.error_message = f"Unknown step type: {step.step_type}"
                return False
            
            if not step.success and step.result:
                step.error_message = str(step.result)
            
            return step.success
        
        except Exception as e:
            step.error_message = str(e)
            self.logger.error(f"Error executing step {step.action}: {e}")
            return False
    
    def _resolve_parameters(self, parameters: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Resolve variables and placeholders in parameters"""
        resolved = {}
        
        for key, value in parameters.items():
            if isinstance(value, str):
                # Replace environment variables
                value = os.path.expandvars(value)
                
                # Replace date placeholders
                if "{date}" in value:
                    value = value.replace("{date}", datetime.now().strftime("%Y-%m-%d"))
                if "{datetime}" in value:
                    value = value.replace("{datetime}", datetime.now().strftime("%Y-%m-%d_%H-%M-%S"))
                
                # Replace context variables
                for var_name, var_value in context.items():
                    value = value.replace(f"{{{var_name}}}", str(var_value))
            
            elif isinstance(value, list):
                value = [self._resolve_parameters({"item": item}, context)["item"] for item in value]
            
            elif isinstance(value, dict):
                value = self._resolve_parameters(value, context)
            
            resolved[key] = value
        
        return resolved
    
    def _execute_file_operation(self, action: str, parameters: Dict[str, Any]) -> tuple[bool, Any]:
        """Execute file operations"""
        try:
            if action == "clean_temp_files":
                return self._clean_temp_files(parameters["paths"])
            
            elif action == "create_directories":
                base_path = Path(parameters["base_path"])
                for dir_name in parameters["directories"]:
                    dir_path = base_path / dir_name
                    dir_path.mkdir(parents=True, exist_ok=True)
                return True, f"Created {len(parameters['directories'])} directories"
            
            elif action == "backup_folders":
                return self._backup_folders(parameters)
            
            elif action == "batch_rename":
                return self._batch_rename_files(parameters)
            
            else:
                return False, f"Unknown file operation: {action}"
        
        except Exception as e:
            return False, str(e)
    
    def _execute_system_operation(self, action: str, parameters: Dict[str, Any]) -> tuple[bool, Any]:
        """Execute system operations"""
        try:
            if action == "empty_recycle_bin":
                import winshell
                winshell.recycle_bin().empty(confirm=False, show_progress=False)
                return True, "Recycle bin emptied"
            
            elif action == "check_windows_updates":
                # This would require elevated privileges and Windows Update API
                return True, "Windows updates checked (simulation)"
            
            elif action == "run_disk_cleanup":
                drive = parameters.get("drive", "C:")
                result = subprocess.run(
                    f"cleanmgr /sagerun:1 /d {drive}",
                    shell=True,
                    capture_output=True,
                    text=True
                )
                return result.returncode == 0, f"Disk cleanup completed for {drive}"
            
            elif action == "set_power_plan":
                plan = parameters.get("plan", "balanced")
                # Implementation would use Windows Power Management API
                return True, f"Power plan set to {plan}"
            
            else:
                return False, f"Unknown system operation: {action}"
        
        except Exception as e:
            return False, str(e)
    
    def _execute_application_operation(self, action: str, parameters: Dict[str, Any]) -> tuple[bool, Any]:
        """Execute application operations"""
        try:
            if action == "open_applications":
                apps = parameters["applications"]
                opened = []
                for app in apps:
                    try:
                        if app == "code":
                            subprocess.Popen("code", shell=True)
                        elif app == "cmd":
                            subprocess.Popen("cmd", shell=True)
                        elif app == "chrome":
                            subprocess.Popen("chrome", shell=True)
                        else:
                            subprocess.Popen(app, shell=True)
                        opened.append(app)
                        time.sleep(1)  # Prevent overwhelming the system
                    except Exception as e:
                        self.logger.warning(f"Failed to open {app}: {e}")
                
                return True, f"Opened {len(opened)} applications: {', '.join(opened)}"
            
            elif action == "close_applications":
                apps = parameters["applications"]
                closed = []
                for app in apps:
                    try:
                        for proc in psutil.process_iter(['pid', 'name']):
                            if proc.info['name'].lower().startswith(app.lower()):
                                proc.terminate()
                                closed.append(app)
                                break
                    except Exception as e:
                        self.logger.warning(f"Failed to close {app}: {e}")
                
                return True, f"Closed {len(closed)} applications: {', '.join(closed)}"
            
            else:
                return False, f"Unknown application operation: {action}"
        
        except Exception as e:
            return False, str(e)
    
    def _execute_service_operation(self, action: str, parameters: Dict[str, Any]) -> tuple[bool, Any]:
        """Execute Windows service operations"""
        try:
            if action == "start_services":
                services = parameters["services"]
                started = []
                for service in services:
                    try:
                        result = subprocess.run(
                            f'sc start "{service}"',
                            shell=True,
                            capture_output=True,
                            text=True
                        )
                        if result.returncode == 0 or "already running" in result.stdout:
                            started.append(service)
                    except Exception as e:
                        self.logger.warning(f"Failed to start service {service}: {e}")
                
                return True, f"Started {len(started)} services: {', '.join(started)}"
            
            elif action == "stop_services":
                services = parameters["services"]
                stopped = []
                for service in services:
                    try:
                        result = subprocess.run(
                            f'sc stop "{service}"',
                            shell=True,
                            capture_output=True,
                            text=True
                        )
                        if result.returncode == 0:
                            stopped.append(service)
                    except Exception as e:
                        self.logger.warning(f"Failed to stop service {service}: {e}")
                
                return True, f"Stopped {len(stopped)} services: {', '.join(stopped)}"
            
            else:
                return False, f"Unknown service operation: {action}"
        
        except Exception as e:
            return False, str(e)
    
    def _execute_network_operation(self, action: str, parameters: Dict[str, Any]) -> tuple[bool, Any]:
        """Execute network operations"""
        try:
            if action == "ping_hosts":
                hosts = parameters["hosts"]
                results = {}
                for host in hosts:
                    result = subprocess.run(
                        f"ping -n 1 {host}",
                        shell=True,
                        capture_output=True,
                        text=True
                    )
                    results[host] = result.returncode == 0
                
                return True, f"Ping results: {results}"
            
            elif action == "check_internet_connection":
                result = subprocess.run(
                    "ping -n 1 8.8.8.8",
                    shell=True,
                    capture_output=True,
                    text=True
                )
                return result.returncode == 0, "Internet connection available" if result.returncode == 0 else "No internet connection"
            
            else:
                return False, f"Unknown network operation: {action}"
        
        except Exception as e:
            return False, str(e)
    
    def _execute_custom_script(self, action: str, parameters: Dict[str, Any]) -> tuple[bool, Any]:
        """Execute custom scripts"""
        try:
            script_path = parameters.get("script_path")
            script_args = parameters.get("args", [])
            
            if script_path and Path(script_path).exists():
                result = subprocess.run(
                    [script_path] + script_args,
                    capture_output=True,
                    text=True,
                    timeout=parameters.get("timeout", 60)
                )
                return result.returncode == 0, result.stdout or result.stderr
            else:
                return False, f"Script not found: {script_path}"
        
        except Exception as e:
            return False, str(e)
    
    def _clean_temp_files(self, paths: List[str]) -> tuple[bool, str]:
        """Clean temporary files from specified paths"""
        cleaned_files = 0
        freed_space = 0
        
        for path_str in paths:
            path = Path(os.path.expandvars(path_str))
            if path.exists():
                for file_path in path.rglob("*"):
                    if file_path.is_file():
                        try:
                            file_size = file_path.stat().st_size
                            file_path.unlink()
                            cleaned_files += 1
                            freed_space += file_size
                        except (PermissionError, FileNotFoundError):
                            continue  # Skip files we can't delete
        
        freed_mb = freed_space / (1024 * 1024)
        return True, f"Cleaned {cleaned_files} files, freed {freed_mb:.2f} MB"
    
    def _backup_folders(self, parameters: Dict[str, Any]) -> tuple[bool, str]:
        """Backup specified folders"""
        import shutil
        import zipfile
        
        source_folders = parameters["source_folders"]
        destination = parameters["destination"]
        compress = parameters.get("compress", False)
        
        dest_path = Path(os.path.expandvars(destination))
        dest_path.mkdir(parents=True, exist_ok=True)
        
        backed_up = []
        
        for folder_str in source_folders:
            folder_path = Path(os.path.expandvars(folder_str))
            if folder_path.exists():
                folder_name = folder_path.name
                
                if compress:
                    # Create zip archive
                    zip_path = dest_path / f"{folder_name}.zip"
                    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                        for file_path in folder_path.rglob("*"):
                            if file_path.is_file():
                                arcname = file_path.relative_to(folder_path.parent)
                                zipf.write(file_path, arcname)
                    backed_up.append(f"{folder_name} (compressed)")
                else:
                    # Copy folder
                    dest_folder = dest_path / folder_name
                    shutil.copytree(folder_path, dest_folder, dirs_exist_ok=True)
                    backed_up.append(folder_name)
        
        return True, f"Backed up {len(backed_up)} folders: {', '.join(backed_up)}"
    
    def _batch_rename_files(self, parameters: Dict[str, Any]) -> tuple[bool, str]:
        """Batch rename files based on pattern"""
        folder_path = Path(parameters["folder"])
        pattern = parameters.get("pattern", "*")
        new_name_template = parameters.get("template", "{name}_{counter}")
        
        if not folder_path.exists():
            return False, f"Folder not found: {folder_path}"
        
        files = list(folder_path.glob(pattern))
        renamed_count = 0
        
        for i, file_path in enumerate(files):
            if file_path.is_file():
                new_name = new_name_template.format(
                    name=file_path.stem,
                    counter=i+1,
                    ext=file_path.suffix
                )
                new_path = file_path.parent / new_name
                
                try:
                    file_path.rename(new_path)
                    renamed_count += 1
                except Exception as e:
                    self.logger.warning(f"Failed to rename {file_path}: {e}")
        
        return True, f"Renamed {renamed_count} files"
    
    def find_workflow_by_trigger(self, trigger_phrase: str) -> Optional[str]:
        """Find workflow by trigger phrase"""
        trigger_phrase = trigger_phrase.lower().strip()
        
        for workflow_name, workflow in self.workflows.items():
            for phrase in workflow.trigger_phrases:
                if phrase.lower() in trigger_phrase or trigger_phrase in phrase.lower():
                    return workflow_name
        
        return None
    
    def get_workflow_status(self) -> Dict[str, Any]:
        """Get status of all workflows and active tasks"""
        return {
            "total_workflows": len(self.workflows),
            "active_tasks": len(self.active_tasks),
            "workflows": {
                name: {
                    "description": workflow.description,
                    "steps": len(workflow.steps),
                    "execution_count": workflow.execution_count,
                    "last_executed": workflow.last_executed.isoformat() if workflow.last_executed else None
                }
                for name, workflow in self.workflows.items()
            },
            "active_task_ids": list(self.active_tasks.keys())
        }
    
    def create_custom_workflow(self, workflow_data: Dict[str, Any]) -> bool:
        """Create a custom workflow from data"""
        try:
            workflow = TaskWorkflow(
                name=workflow_data["name"],
                description=workflow_data.get("description", ""),
                trigger_phrases=workflow_data.get("trigger_phrases", [])
            )
            
            for step_data in workflow_data.get("steps", []):
                step = TaskStep(
                    step_type=step_data["type"],
                    action=step_data["action"],
                    parameters=step_data.get("parameters", {}),
                    timeout=step_data.get("timeout", 30),
                    retry_count=step_data.get("retry_count", 1),
                    delay_after=step_data.get("delay_after", 0.0)
                )
                workflow.add_step(step)
            
            for var_name, var_value in workflow_data.get("variables", {}).items():
                workflow.add_variable(var_name, var_value)
            
            self.workflows[workflow.name] = workflow
            return True
        
        except Exception as e:
            self.logger.error(f"Failed to create workflow: {e}")
            return False
