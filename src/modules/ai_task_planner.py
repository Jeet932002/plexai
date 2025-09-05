"""
AI-Powered Task Planning Module
Uses AI to break down complex requests into executable steps and create workflows.
"""

import os
import json
import logging
import re
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from pathlib import Path

class AITaskPlanner:
    """AI-powered task planning and workflow generation"""
    
    def __init__(self, config: Dict[str, Any], openrouter_assistant=None):
        self.config = config.get('ai_task_planner', {})
        self.logger = logging.getLogger(__name__)
        
        # AI assistant for task planning
        self.openrouter_assistant = openrouter_assistant
        
        # Planning settings
        self.max_steps = self.config.get('max_steps', 20)
        self.enable_smart_planning = self.config.get('enable_smart_planning', True)
        self.auto_create_workflows = self.config.get('auto_create_workflows', True)
        
        # Task templates and knowledge base
        self.task_templates = self._load_task_templates()
        self.command_patterns = self._load_command_patterns()
        
        self.logger.info("AI Task Planner initialized")
    
    def _load_task_templates(self) -> Dict[str, Dict[str, Any]]:
        """Load predefined task templates"""
        return {
            "system_optimization": {
                "description": "Optimize system performance and clean up",
                "steps": [
                    {"type": "file_operation", "action": "clean_temp_files", "priority": "high"},
                    {"type": "system_operation", "action": "empty_recycle_bin", "priority": "medium"},
                    {"type": "system_operation", "action": "run_disk_cleanup", "priority": "high"},
                    {"type": "system_operation", "action": "defragment_disk", "priority": "low"}
                ],
                "estimated_duration": 300,
                "requirements": ["admin_privileges"]
            },
            "development_environment": {
                "description": "Set up complete development environment",
                "steps": [
                    {"type": "application", "action": "open_applications", "priority": "high"},
                    {"type": "file_operation", "action": "create_directories", "priority": "medium"},
                    {"type": "service_operation", "action": "start_services", "priority": "medium"},
                    {"type": "network_operation", "action": "check_internet_connection", "priority": "low"}
                ],
                "estimated_duration": 120,
                "requirements": ["development_tools"]
            },
            "backup_routine": {
                "description": "Comprehensive backup of important data",
                "steps": [
                    {"type": "file_operation", "action": "backup_folders", "priority": "high"},
                    {"type": "network_operation", "action": "sync_cloud_storage", "priority": "medium"},
                    {"type": "system_operation", "action": "create_system_restore_point", "priority": "low"}
                ],
                "estimated_duration": 600,
                "requirements": ["storage_space", "network_access"]
            },
            "security_check": {
                "description": "Perform comprehensive security check",
                "steps": [
                    {"type": "system_operation", "action": "run_antivirus_scan", "priority": "high"},
                    {"type": "system_operation", "action": "check_windows_updates", "priority": "high"},
                    {"type": "network_operation", "action": "check_firewall_status", "priority": "medium"},
                    {"type": "system_operation", "action": "review_startup_programs", "priority": "low"}
                ],
                "estimated_duration": 900,
                "requirements": ["admin_privileges", "network_access"]
            }
        }
    
    def _load_command_patterns(self) -> Dict[str, List[str]]:
        """Load command patterns for task recognition"""
        return {
            "optimization": [
                "optimize", "speed up", "clean up", "performance", "faster", "cleanup"
            ],
            "backup": [
                "backup", "save", "archive", "protect", "secure data", "copy files"
            ],
            "development": [
                "develop", "code", "programming", "IDE", "coding setup", "dev environment"
            ],
            "security": [
                "security", "scan", "virus check", "malware", "protect", "secure"
            ],
            "maintenance": [
                "maintain", "check system", "health check", "diagnostic", "repair"
            ],
            "automation": [
                "automate", "schedule", "recurring", "routine", "automatic"
            ]
        }
    
    def analyze_complex_request(self, request: str) -> Dict[str, Any]:
        """Analyze a complex request and break it down into actionable steps"""
        try:
            self.logger.info(f"Analyzing complex request: {request}")
            
            # First, try to match with existing templates
            template_match = self._match_template(request)
            if template_match:
                return self._create_plan_from_template(template_match, request)
            
            # If no template match, use AI to plan
            if self.enable_smart_planning and self.openrouter_assistant:
                return self._create_ai_plan(request)
            
            # Fallback to simple pattern matching
            return self._create_simple_plan(request)
        
        except Exception as e:
            self.logger.error(f"Error analyzing complex request: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _match_template(self, request: str) -> Optional[str]:
        """Match request with existing templates"""
        request_lower = request.lower()
        
        for template_name, patterns in self.command_patterns.items():
            for pattern in patterns:
                if pattern in request_lower:
                    if template_name in self.task_templates:
                        return template_name
        
        return None
    
    def _create_plan_from_template(self, template_name: str, request: str) -> Dict[str, Any]:
        """Create execution plan from template"""
        template = self.task_templates[template_name]
        
        return {
            "success": True,
            "plan_type": "template",
            "template_name": template_name,
            "description": template["description"],
            "steps": template["steps"],
            "estimated_duration": template["estimated_duration"],
            "requirements": template.get("requirements", []),
            "original_request": request
        }
    
    def _create_ai_plan(self, request: str) -> Dict[str, Any]:
        """Use AI to create a detailed execution plan"""
        try:
            planning_prompt = f"""
            Analyze this complex request and create a detailed execution plan:
            Request: "{request}"
            
            Create a step-by-step plan using these available step types:
            - file_operation: clean_temp_files, create_directories, backup_folders, batch_rename
            - system_operation: empty_recycle_bin, run_disk_cleanup, check_windows_updates, set_power_plan
            - application: open_applications, close_applications
            - service_operation: start_services, stop_services
            - network_operation: ping_hosts, check_internet_connection
            - custom_script: run custom scripts or commands
            
            Respond with a JSON object containing:
            {{
                "plan_name": "short_name_for_plan",
                "description": "what this plan accomplishes",
                "steps": [
                    {{
                        "type": "step_type",
                        "action": "specific_action",
                        "parameters": {{"key": "value"}},
                        "priority": "high/medium/low",
                        "timeout": 30,
                        "description": "what this step does"
                    }}
                ],
                "estimated_duration": 300,
                "requirements": ["any_special_requirements"],
                "complexity": "low/medium/high",
                "success_criteria": "how to know if the plan succeeded"
            }}
            
            Keep plans practical and focused on what can actually be accomplished.
            """
            
            # Get AI response
            response = self.openrouter_assistant.process_command(
                planning_prompt,
                context={"task": "task_planning", "timestamp": datetime.now().isoformat()}
            )
            
            # Try to parse JSON from response
            plan_data = self._extract_json_from_response(response)
            
            if plan_data:
                return {
                    "success": True,
                    "plan_type": "ai_generated",
                    "description": plan_data.get("description", "AI-generated plan"),
                    "steps": plan_data.get("steps", []),
                    "estimated_duration": plan_data.get("estimated_duration", 300),
                    "requirements": plan_data.get("requirements", []),
                    "complexity": plan_data.get("complexity", "medium"),
                    "success_criteria": plan_data.get("success_criteria", "All steps completed"),
                    "original_request": request,
                    "ai_response": response
                }
            else:
                # Fallback if JSON parsing fails
                return self._create_simple_plan_from_ai_response(request, response)
        
        except Exception as e:
            self.logger.error(f"Error creating AI plan: {e}")
            return self._create_simple_plan(request)
    
    def _extract_json_from_response(self, response: str) -> Optional[Dict[str, Any]]:
        """Extract JSON object from AI response"""
        try:
            # Try to find JSON in the response
            json_pattern = r'\{.*\}'
            match = re.search(json_pattern, response, re.DOTALL)
            
            if match:
                json_str = match.group(0)
                return json.loads(json_str)
            
            # Try to parse the entire response as JSON
            return json.loads(response)
        
        except (json.JSONDecodeError, AttributeError):
            return None
    
    def _create_simple_plan_from_ai_response(self, request: str, ai_response: str) -> Dict[str, Any]:
        """Create a simple plan from AI response when JSON parsing fails"""
        # Extract action words from the response
        action_words = re.findall(r'\b(?:open|close|run|start|stop|clean|backup|check|create|delete)\b', ai_response.lower())
        
        steps = []
        if "clean" in action_words or "cleanup" in ai_response.lower():
            steps.append({
                "type": "file_operation",
                "action": "clean_temp_files",
                "parameters": {"paths": ["%TEMP%", "%TMP%"]},
                "priority": "high",
                "timeout": 60,
                "description": "Clean temporary files"
            })
        
        if "backup" in action_words:
            steps.append({
                "type": "file_operation",
                "action": "backup_folders",
                "parameters": {
                    "source_folders": ["%USERPROFILE%\\Documents", "%USERPROFILE%\\Desktop"],
                    "destination": "D:\\Backups\\{date}",
                    "compress": True
                },
                "priority": "high",
                "timeout": 300,
                "description": "Backup important folders"
            })
        
        if "open" in action_words:
            steps.append({
                "type": "application",
                "action": "open_applications",
                "parameters": {"applications": ["notepad", "cmd"]},
                "priority": "medium",
                "timeout": 30,
                "description": "Open applications"
            })
        
        return {
            "success": True,
            "plan_type": "ai_simple",
            "description": f"Simple plan based on AI analysis of: {request}",
            "steps": steps or [{"type": "custom_script", "action": "echo", "parameters": {"message": "Plan created"}}],
            "estimated_duration": len(steps) * 60,
            "requirements": [],
            "original_request": request,
            "ai_response": ai_response
        }
    
    def _create_simple_plan(self, request: str) -> Dict[str, Any]:
        """Create a simple plan using pattern matching"""
        request_lower = request.lower()
        steps = []
        
        # Simple pattern-based step creation
        if any(word in request_lower for word in ["clean", "cleanup", "optimize"]):
            steps.append({
                "type": "file_operation",
                "action": "clean_temp_files",
                "parameters": {"paths": ["%TEMP%", "%TMP%"]},
                "priority": "high",
                "timeout": 60,
                "description": "Clean temporary files"
            })
        
        if any(word in request_lower for word in ["backup", "save"]):
            steps.append({
                "type": "file_operation",
                "action": "backup_folders",
                "parameters": {
                    "source_folders": ["%USERPROFILE%\\Documents"],
                    "destination": "D:\\Backups\\{date}",
                    "compress": True
                },
                "priority": "high",
                "timeout": 300,
                "description": "Backup documents"
            })
        
        if any(word in request_lower for word in ["open", "start", "launch"]):
            apps = []
            if "notepad" in request_lower:
                apps.append("notepad")
            if "calculator" in request_lower:
                apps.append("calc")
            if "chrome" in request_lower or "browser" in request_lower:
                apps.append("chrome")
            
            if apps:
                steps.append({
                    "type": "application",
                    "action": "open_applications",
                    "parameters": {"applications": apps},
                    "priority": "medium",
                    "timeout": 30,
                    "description": f"Open applications: {', '.join(apps)}"
                })
        
        return {
            "success": True,
            "plan_type": "simple",
            "description": f"Simple plan for: {request}",
            "steps": steps or [{"type": "custom_script", "action": "echo", "parameters": {"message": "Simple action completed"}}],
            "estimated_duration": len(steps) * 30,
            "requirements": [],
            "original_request": request
        }
    
    def create_workflow_from_plan(self, plan: Dict[str, Any], workflow_name: str) -> Dict[str, Any]:
        """Convert an execution plan into a workflow"""
        try:
            if not plan.get("success"):
                return {"success": False, "error": "Invalid plan provided"}
            
            # Create workflow data structure
            workflow_data = {
                "name": workflow_name,
                "description": plan.get("description", f"Auto-generated workflow: {workflow_name}"),
                "trigger_phrases": [plan.get("original_request", workflow_name)],
                "variables": {
                    "created_by": "ai_task_planner",
                    "created_at": datetime.now().isoformat(),
                    "plan_type": plan.get("plan_type", "unknown")
                },
                "steps": []
            }
            
            # Convert plan steps to workflow steps
            for i, step in enumerate(plan.get("steps", [])):
                workflow_step = {
                    "type": step.get("type", "custom_script"),
                    "action": step.get("action", "echo"),
                    "parameters": step.get("parameters", {}),
                    "timeout": step.get("timeout", 30),
                    "retry_count": 1,
                    "delay_after": 1.0 if i < len(plan.get("steps", [])) - 1 else 0.0
                }
                workflow_data["steps"].append(workflow_step)
            
            return {
                "success": True,
                "workflow_data": workflow_data,
                "estimated_duration": plan.get("estimated_duration", 300),
                "requirements": plan.get("requirements", [])
            }
        
        except Exception as e:
            self.logger.error(f"Error creating workflow from plan: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def suggest_improvements(self, workflow_execution_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Suggest improvements based on workflow execution history"""
        try:
            if not workflow_execution_history:
                return {"success": False, "error": "No execution history provided"}
            
            suggestions = []
            
            # Analyze execution times
            execution_times = [h.get("duration", 0) for h in workflow_execution_history if h.get("success")]
            if execution_times:
                avg_time = sum(execution_times) / len(execution_times)
                max_time = max(execution_times)
                
                if max_time > avg_time * 1.5:
                    suggestions.append({
                        "type": "performance",
                        "issue": "Inconsistent execution times",
                        "suggestion": "Consider adding retry logic or timeout adjustments",
                        "priority": "medium"
                    })
            
            # Analyze failure patterns
            failed_executions = [h for h in workflow_execution_history if not h.get("success")]
            if len(failed_executions) > len(workflow_execution_history) * 0.2:  # >20% failure rate
                common_errors = {}
                for execution in failed_executions:
                    error = execution.get("error", "Unknown error")
                    common_errors[error] = common_errors.get(error, 0) + 1
                
                most_common_error = max(common_errors.items(), key=lambda x: x[1])[0] if common_errors else "Unknown"
                
                suggestions.append({
                    "type": "reliability",
                    "issue": f"High failure rate ({len(failed_executions)}/{len(workflow_execution_history)})",
                    "suggestion": f"Address common error: {most_common_error}",
                    "priority": "high"
                })
            
            # Suggest optimizations
            if avg_time > 300:  # > 5 minutes
                suggestions.append({
                    "type": "optimization",
                    "issue": "Long execution time",
                    "suggestion": "Consider parallelizing independent steps or reducing timeouts",
                    "priority": "low"
                })
            
            return {
                "success": True,
                "suggestions": suggestions,
                "analysis": {
                    "total_executions": len(workflow_execution_history),
                    "success_rate": len([h for h in workflow_execution_history if h.get("success")]) / len(workflow_execution_history),
                    "average_duration": avg_time if execution_times else 0
                }
            }
        
        except Exception as e:
            self.logger.error(f"Error suggesting improvements: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def generate_task_variations(self, base_task: str) -> List[str]:
        """Generate variations of a task for better voice recognition"""
        variations = [base_task]
        
        # Common variations
        variation_patterns = {
            "run": ["execute", "start", "perform", "do"],
            "system": ["computer", "PC", "machine"],
            "maintenance": ["cleanup", "optimization", "tune-up"],
            "backup": ["save", "archive", "copy", "secure"],
            "check": ["verify", "examine", "inspect", "test"]
        }
        
        base_lower = base_task.lower()
        for original, alternatives in variation_patterns.items():
            if original in base_lower:
                for alt in alternatives:
                    variations.append(base_task.lower().replace(original, alt))
        
        # Add common prefixes
        prefixes = ["please", "can you", "would you", "I need to", "help me"]
        for prefix in prefixes:
            variations.append(f"{prefix} {base_task.lower()}")
        
        return list(set(variations))  # Remove duplicates
