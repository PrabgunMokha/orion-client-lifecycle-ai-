import json
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum

class ChangeType(Enum):
    NEW_FEATURE = "new_feature"
    MODIFICATION = "modification"
    REMOVAL = "removal"
    BUG_FIX = "bug_fix"

class ChangeImpact(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class ScopeChange:
    id: str
    title: str
    description: str
    change_type: ChangeType
    impact: ChangeImpact
    estimated_hours: int
    requested_by: str
    date_requested: str
    status: str = "pending"
    justification: str = ""

class ScopeMonitor:
    def __init__(self):
        self.scope_changes = []
        self.original_requirements = {}
        self.current_scope = {}
        self.change_threshold = 20  # 20% scope change threshold
        
    def initialize_scope(self, project_plan: Dict[str, Any]):
        """Initializes the original project scope baseline"""
        self.original_requirements = project_plan.get('requirements', {})
        self.current_scope = self.original_requirements.copy()
        
        # Store original tasks and hours
        self.original_tasks = project_plan.get('tasks', [])
        self.original_hours = sum(task.get('estimated_hours', 0) for task in self.original_tasks)
        
    def detect_scope_changes(self, current_requirements: Dict[str, Any], 
                            current_tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detects changes between current state and original scope
        """
        changes = []
        
        # Detect feature changes
        original_features = set(self.original_requirements.get('features', []))
        current_features = set(current_requirements.get('features', []))
        
        # New features
        new_features = current_features - original_features
        for feature in new_features:
            change = self._create_scope_change(
                f"New Feature: {feature}",
                f"Client requested new feature: {feature}",
                ChangeType.NEW_FEATURE,
                self._estimate_feature_impact(feature),
                current_requirements.get('client_name', 'Client')
            )
            changes.append(change)
        
        # Removed features
        removed_features = original_features - current_features
        for feature in removed_features:
            change = self._create_scope_change(
                f"Removed Feature: {feature}",
                f"Client removed feature: {feature}",
                ChangeType.REMOVAL,
                ChangeImpact.LOW,
                current_requirements.get('client_name', 'Client')
            )
            changes.append(change)
        
        # Detect task changes
        task_changes = self._detect_task_changes(current_tasks)
        changes.extend(task_changes)
        
        return changes
    
    def _detect_task_changes(self, current_tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detects task-level changes"""
        changes = []
        
        current_task_dict = {task['id']: task for task in current_tasks}
        original_task_dict = {task['id']: task for task in self.original_tasks}
        
        # New tasks
        new_task_ids = set(current_task_dict.keys()) - set(original_task_dict.keys())
        for task_id in new_task_ids:
            task = current_task_dict[task_id]
            change = self._create_scope_change(
                f"New Task: {task['title']}",
                f"Additional task added: {task['description']}",
                ChangeType.NEW_FEATURE,
                self._hours_to_impact(task.get('estimated_hours', 0)),
                "Project Team"
            )
            changes.append(change)
        
        # Modified tasks (hours change)
        common_task_ids = set(current_task_dict.keys()) & set(original_task_dict.keys())
        for task_id in common_task_ids:
            current_task = current_task_dict[task_id]
            original_task = original_task_dict[task_id]
            
            current_hours = current_task.get('estimated_hours', 0)
            original_hours = original_task.get('estimated_hours', 0)
            
            if abs(current_hours - original_hours) > 4:  # 4+ hour difference
                change = self._create_scope_change(
                    f"Modified Task: {current_task['title']}",
                    f"Task effort changed from {original_hours}h to {current_hours}h",
                    ChangeType.MODIFICATION,
                    self._hours_to_impact(abs(current_hours - original_hours)),
                    "Project Team"
                )
                changes.append(change)
        
        return changes
    
    def _create_scope_change(self, title: str, description: str, 
                           change_type: ChangeType, impact: ChangeImpact,
                           requested_by: str) -> Dict[str, Any]:
        """Creates a scope change object"""
        change_id = f"SCOPE-{datetime.now().strftime('%Y%m%d')}-{len(self.scope_changes) + 1:03d}"
        
        return {
            "id": change_id,
            "title": title,
            "description": description,
            "change_type": change_type.value,
            "impact": impact.value,
            "estimated_hours": self._impact_to_hours(impact),
            "requested_by": requested_by,
            "date_requested": datetime.now().isoformat(),
            "status": "pending",
            "justification": ""
        }
    
    def _estimate_feature_impact(self, feature: str) -> ChangeImpact:
        """Estimates impact based on feature complexity"""
        feature_lower = feature.lower()
        
        high_impact_keywords = ['integration', 'advanced', 'complex', 'system', 'architecture']
        medium_impact_keywords = ['dashboard', 'management', 'admin', 'user', 'payment']
        
        if any(keyword in feature_lower for keyword in high_impact_keywords):
            return ChangeImpact.HIGH
        elif any(keyword in feature_lower for keyword in medium_impact_keywords):
            return ChangeImpact.MEDIUM
        else:
            return ChangeImpact.LOW
    
    def _hours_to_impact(self, hours: int) -> ChangeImpact:
        """Converts hours to impact level"""
        if hours >= 40:
            return ChangeImpact.HIGH
        elif hours >= 16:
            return ChangeImpact.MEDIUM
        else:
            return ChangeImpact.LOW
    
    def _impact_to_hours(self, impact: ChangeImpact) -> int:
        """Converts impact to hours"""
        impact_hours = {
            ChangeImpact.LOW: 8,
            ChangeImpact.MEDIUM: 24,
            ChangeImpact.HIGH: 48,
            ChangeImpact.CRITICAL: 80
        }
        return impact_hours.get(impact, 16)
    
    def calculate_scope_variance(self, current_tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Calculates variance between current scope and original scope
        """
        current_total_hours = sum(task.get('estimated_hours', 0) for task in current_tasks)
        
        hour_variance = current_total_hours - self.original_hours
        percentage_variance = (hour_variance / self.original_hours) * 100 if self.original_hours > 0 else 0
        
        return {
            "original_hours": self.original_hours,
            "current_hours": current_total_hours,
            "hour_variance": hour_variance,
            "percentage_variance": round(percentage_variance, 2),
            "is_within_threshold": abs(percentage_variance) <= self.change_threshold,
            "threshold": self.change_threshold
        }
    
    def generate_scope_report(self, current_requirements: Dict[str, Any], 
                            current_tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generates comprehensive scope monitoring report
        """
        # Detect changes
        detected_changes = self.detect_scope_changes(current_requirements, current_tasks)
        
        # Calculate variance
        variance = self.calculate_scope_variance(current_tasks)
        
        # Generate alerts
        alerts = self._generate_scope_alerts(variance, detected_changes)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(variance, detected_changes)
        
        report = {
            "report_date": datetime.now().isoformat(),
            "project_title": "Current Project",
            "scope_variance": variance,
            "detected_changes": detected_changes,
            "total_changes": len(detected_changes),
            "change_summary": self._summarize_changes(detected_changes),
            "alerts": alerts,
            "recommendations": recommendations,
            "change_approval_status": self._get_approval_status(detected_changes)
        }
        
        return report
    
    def _summarize_changes(self, changes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generates summary of changes"""
        if not changes:
            return {"total_hours": 0, "by_type": {}, "by_impact": {}}
        
        total_hours = sum(change.get('estimated_hours', 0) for change in changes)
        
        by_type = {}
        by_impact = {}
        
        for change in changes:
            change_type = change.get('change_type', 'unknown')
            impact = change.get('impact', 'unknown')
            
            by_type[change_type] = by_type.get(change_type, 0) + 1
            by_impact[impact] = by_impact.get(impact, 0) + 1
        
        return {
            "total_hours": total_hours,
            "by_type": by_type,
            "by_impact": by_impact
        }
    
    def _generate_scope_alerts(self, variance: Dict[str, Any], 
                             changes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generates scope-related alerts"""
        alerts = []
        
        # Variance threshold alert
        if not variance.get('is_within_threshold', True):
            alerts.append({
                "type": "threshold_breach",
                "severity": "high",
                "message": f"Scope variance ({variance['percentage_variance']}%) exceeds threshold ({variance['threshold']}%)",
                "action_required": "Immediate review and approval needed"
            })
        
        # High impact changes alert
        high_impact_changes = [c for c in changes if c.get('impact') == 'high']
        if high_impact_changes:
            alerts.append({
                "type": "high_impact_changes",
                "severity": "medium",
                "message": f"{len(high_impact_changes)} high-impact scope changes detected",
                "action_required": "Stakeholder approval required"
            })
        
        # Too many changes alert
        if len(changes) > 5:
            alerts.append({
                "type": "excessive_changes",
                "severity": "medium",
                "message": f"High number of scope changes ({len(changes)}) detected",
                "action_required": "Consider scope freeze or change control"
            })
        
        return alerts
    
    def _generate_recommendations(self, variance: Dict[str, Any], 
                                changes: List[Dict[str, Any]]) -> List[str]:
        """Generates scope management recommendations"""
        recommendations = []
        
        if not variance.get('is_within_threshold', True):
            recommendations.append("Schedule scope review meeting with stakeholders")
            recommendations.append("Update project timeline and budget estimates")
        
        if len(changes) > 3:
            recommendations.append("Implement stricter change control process")
            recommendations.append("Consider scope freeze for current sprint")
        
        high_impact_changes = [c for c in changes if c.get('impact') == 'high']
        if high_impact_changes:
            recommendations.append("Get formal approval for high-impact changes")
            recommendations.append("Assess impact on project dependencies")
        
        if variance['percentage_variance'] > 30:
            recommendations.append("Consider project re-planning")
            recommendations.append("Evaluate need for additional resources")
        
        return recommendations
    
    def _get_approval_status(self, changes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Tracks change approval status"""
        pending = len([c for c in changes if c.get('status') == 'pending'])
        approved = len([c for c in changes if c.get('status') == 'approved'])
        rejected = len([c for c in changes if c.get('status') == 'rejected'])
        
        return {
            "pending": pending,
            "approved": approved,
            "rejected": rejected,
            "total": len(changes)
        }
    
    def save_scope_report(self, report: Dict[str, Any], filename: str = None) -> str:
        """Saves scope report to file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"scope_report_{timestamp}.json"
        
        with open(f"data/{filename}", 'w') as f:
            json.dump(report, f, indent=2)
        
        return filename
