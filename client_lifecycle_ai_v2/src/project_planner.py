import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import Enum
from typing import Any, Dict, List


class TaskStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    BLOCKED = "blocked"


class TaskPriority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Task:
    id: str
    title: str
    description: str
    estimated_hours: int
    priority: TaskPriority
    status: TaskStatus
    dependencies: List[str]
    phase: str
    assignee: str | None = None
    start_date: str | None = None
    end_date: str | None = None


class ProjectPlanner:
    def __init__(self):
        self.tasks: List[Task] = []

    def create_project_plan(self, proposal: Dict[str, Any]) -> Dict[str, Any]:
        requirements = proposal.get("requirements", {})
        tasks = self._generate_tasks(requirements)
        timeline = self._calculate_timeline(tasks)
        resources = self._allocate_resources(tasks, requirements)
        milestones = self._generate_milestones(tasks)

        return {
            "project_title": proposal.get("project_title", "New Project"),
            "client_name": proposal.get("client_name", "Client"),
            "created_date": datetime.now().isoformat(),
            "estimated_duration": timeline["total_calendar_days"],
            "total_tasks": len(tasks),
            "tasks": [self._task_to_dict(task) for task in tasks],
            "timeline": timeline,
            "resources": resources,
            "milestones": milestones,
            "budget": proposal.get("pricing", {}),
            "risks": self._identify_risks(requirements),
            "requirements": requirements,
            "scope_control_plan": self._build_scope_control_plan(proposal, tasks),
        }

    def _generate_tasks(self, requirements: Dict[str, Any]) -> List[Task]:
        project_type = requirements.get("project_type", "web_application")
        features = requirements.get("features", [])
        tasks: List[Task] = [
            Task("DISC-001", "Discovery Workshop", "Clarify vague requirements and confirm MVP boundaries", 12, TaskPriority.HIGH, TaskStatus.PENDING, [], "discovery"),
            Task("DISC-002", "Scope Baseline", "Document assumptions, acceptance criteria, and change triggers", 8, TaskPriority.HIGH, TaskStatus.PENDING, ["DISC-001"], "discovery"),
            Task("ARCH-001", "Solution Design", "Define architecture, environments, and integration approach", 16, TaskPriority.HIGH, TaskStatus.PENDING, ["DISC-001"], "design"),
            Task("DES-001", "UX and Workflow Design", "Create the screens and workflow map for the MVP", 20, TaskPriority.MEDIUM, TaskStatus.PENDING, ["DISC-001"], "design"),
        ]

        project_task_templates = {
            "web_application": [
                ("DEV-001", "Frontend Foundation", 28, ["DES-001", "ARCH-001"], "build"),
                ("DEV-002", "Backend Foundation", 28, ["ARCH-001"], "build"),
                ("DEV-003", "Database and Auth Setup", 20, ["ARCH-001"], "build"),
            ],
            "mobile_app": [
                ("DEV-001", "Mobile App Foundation", 32, ["DES-001", "ARCH-001"], "build"),
                ("DEV-002", "Backend and Sync Services", 28, ["ARCH-001"], "build"),
                ("DEV-003", "Push and Device Integrations", 20, ["DEV-001"], "build"),
            ],
            "api_development": [
                ("DEV-001", "API Contract Design", 20, ["ARCH-001"], "build"),
                ("DEV-002", "Core API Implementation", 28, ["DEV-001"], "build"),
                ("DEV-003", "Auth and Rate Limiting", 16, ["DEV-001"], "build"),
            ],
            "data_analytics": [
                ("DEV-001", "Data Model and ETL", 28, ["ARCH-001"], "build"),
                ("DEV-002", "Dashboard Implementation", 24, ["DES-001", "DEV-001"], "build"),
                ("DEV-003", "Reporting Automation", 20, ["DEV-001"], "build"),
            ],
            "ai_ml_solution": [
                ("DEV-001", "AI Workflow Design", 24, ["ARCH-001"], "build"),
                ("DEV-002", "Prompt and Logic Implementation", 28, ["DEV-001"], "build"),
                ("DEV-003", "Quality and Guardrail Tuning", 24, ["DEV-002"], "build"),
            ],
        }

        for task_id, title, hours, deps, phase in project_task_templates.get(project_type, project_task_templates["web_application"]):
            tasks.append(
                Task(task_id, title, f"{title} for the approved MVP", hours, TaskPriority.HIGH, TaskStatus.PENDING, deps, phase)
            )

        feature_dependency = "DEV-001"
        for index, feature in enumerate(features, start=1):
            tasks.append(
                Task(
                    f"FEAT-{index:03d}",
                    f"Implement {feature}",
                    f"Build and validate the {feature.lower()} workflow",
                    self._estimate_feature_hours(feature),
                    TaskPriority.MEDIUM,
                    TaskStatus.PENDING,
                    [feature_dependency],
                    "build",
                )
            )

        tasks.extend(
            [
                Task("TEST-001", "System QA", "Run functional, edge-case, and regression checks", 24, TaskPriority.HIGH, TaskStatus.PENDING, [task.id for task in tasks if task.phase == "build"], "qa"),
                Task("TEST-002", "Stakeholder UAT", "Validate approved scope against acceptance criteria", 12, TaskPriority.MEDIUM, TaskStatus.PENDING, ["TEST-001"], "qa"),
                Task("REL-001", "Launch and Handover", "Deploy the release and hand over runbooks", 10, TaskPriority.HIGH, TaskStatus.PENDING, ["TEST-002"], "launch"),
            ]
        )
        return tasks

    def _estimate_feature_hours(self, feature: str) -> int:
        feature_lower = feature.lower()
        if any(keyword in feature_lower for keyword in ["analytics", "ai", "real-time", "integration", "telemedicine"]):
            return 30
        if any(keyword in feature_lower for keyword in ["dashboard", "payment", "admin", "inventory", "booking"]):
            return 20
        return 12

    def _calculate_timeline(self, tasks: List[Task]) -> Dict[str, Any]:
        total_hours = sum(task.estimated_hours for task in tasks)
        total_work_days = max(1, round(total_hours / 8))
        total_calendar_days = max(5, round(total_work_days * 7 / 5))
        start_date = datetime.now()
        end_date = start_date + timedelta(days=total_calendar_days)
        return {
            "total_hours": total_hours,
            "total_work_days": total_work_days,
            "total_calendar_days": total_calendar_days,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
            "critical_path": self._find_critical_path(tasks),
        }

    def _find_critical_path(self, tasks: List[Task]) -> List[str]:
        return [task.id for task in tasks if task.priority in {TaskPriority.HIGH, TaskPriority.CRITICAL}]

    def _allocate_resources(self, tasks: List[Task], requirements: Dict[str, Any]) -> Dict[str, Any]:
        total_hours = sum(task.estimated_hours for task in tasks)
        team = {
            "project_lead": 1,
            "product_engineer": 1 if total_hours < 180 else 2,
            "qa_engineer": 1,
            "designer": 1 if requirements.get("project_type") != "api_development" else 0,
        }
        if requirements.get("project_type") in {"ai_ml_solution", "data_analytics"}:
            team["ai_data_specialist"] = 1
        total_members = sum(team.values())
        return {
            "team_composition": team,
            "total_team_members": total_members,
            "estimated_cost_per_hour": 1500,
            "total_resource_cost": total_hours * 1500,
        }

    def _generate_milestones(self, tasks: List[Task]) -> List[Dict[str, Any]]:
        phases = ["discovery", "design", "build", "qa", "launch"]
        phase_names = {
            "discovery": "Discovery Complete",
            "design": "Solution Approved",
            "build": "MVP Build Complete",
            "qa": "Testing Sign-off",
            "launch": "Launch and Handover",
        }
        milestones = []
        for phase in phases:
            phase_tasks = [task for task in tasks if task.phase == phase]
            if phase_tasks:
                milestones.append(
                    {
                        "name": phase_names[phase],
                        "phase": phase,
                        "tasks": [task.id for task in phase_tasks],
                        "estimated_hours": sum(task.estimated_hours for task in phase_tasks),
                    }
                )
        return milestones

    def _identify_risks(self, requirements: Dict[str, Any]) -> List[Dict[str, str]]:
        risks = [
            {
                "name": "Scope drift from unclear intake",
                "probability": "medium",
                "impact": "high",
                "mitigation": "Baseline assumptions in discovery and require approval before feature expansion.",
            },
            {
                "name": "Third-party integration dependency",
                "probability": "medium",
                "impact": "medium",
                "mitigation": "Validate external APIs and access during week one.",
            },
        ]
        if requirements.get("timeline") == "rush":
            risks.append(
                {
                    "name": "Compressed QA cycle",
                    "probability": "high",
                    "impact": "high",
                    "mitigation": "Reduce release scope and lock change requests early.",
                }
            )
        return risks

    def _build_scope_control_plan(self, proposal: Dict[str, Any], tasks: List[Task]) -> Dict[str, Any]:
        baseline_hours = sum(task.estimated_hours for task in tasks)
        return {
            "baseline_hours": baseline_hours,
            "scope_review_points": [
                "End of discovery",
                "Before build starts",
                "Before launch approval",
            ],
            "change_gate_rules": proposal.get("scope_control", {}).get("change_policy", []),
            "acceptance_model": "Each milestone requires approval against written acceptance criteria before the next phase starts.",
        }

    def _task_to_dict(self, task: Task) -> Dict[str, Any]:
        return {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "estimated_hours": task.estimated_hours,
            "priority": task.priority.value,
            "status": task.status.value,
            "dependencies": task.dependencies,
            "phase": task.phase,
            "assignee": task.assignee,
            "start_date": task.start_date,
            "end_date": task.end_date,
        }

    def save_project_plan(self, plan: Dict[str, Any], filename: str | None = None) -> str:
        if not filename:
            filename = f"project_plan_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        return filename
