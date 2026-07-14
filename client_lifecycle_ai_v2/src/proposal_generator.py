import json
import re
from datetime import datetime
from typing import Any, Dict, List


class ProposalGenerator:
    """Deterministic proposal generator that works offline and handles vague intake."""

    PROJECT_TYPE_KEYWORDS = {
        "web_application": ["ecommerce", "store", "marketplace", "website", "portal", "checkout", "booking"],
        "mobile_app": ["mobile", "ios", "android", "field team", "push notification", "device"],
        "api_development": ["api", "integration", "webhook", "sync"],
        "data_analytics": ["analytics", "reporting", "dashboard", "spreadsheet", "insight"],
        "ai_ml_solution": ["ai", "ml", "machine learning", "assistant", "prompt"],
    }

    FEATURE_MAP = {
        "login": "User Authentication",
        "auth": "User Authentication",
        "dashboard": "Dashboard",
        "payment": "Payment Gateway",
        "checkout": "Payment Gateway",
        "admin": "Admin Panel",
        "inventory": "Inventory Management",
        "stock": "Inventory Management",
        "product": "Product Catalog",
        "buy": "Payment Gateway",
        "catalog": "Product Catalog",
        "chat": "Real-time Chat",
        "message": "Messaging",
        "file": "File Upload",
        "upload": "File Upload",
        "email": "Email Notifications",
        "notification": "Notifications",
        "search": "Search Functionality",
        "report": "Reporting",
        "analytics": "Analytics Dashboard",
        "booking": "Booking Workflow",
        "appointment": "Appointment Scheduling",
        "student": "Student Management",
        "course": "Course Management",
        "crm": "CRM Workflow",
        "lead": "Lead Tracking",
        "patient": "Patient Records",
        "doctor": "Provider Portal",
        "telemedicine": "Telemedicine Sessions",
        "warehouse": "Warehouse Operations",
        "approval": "Approval Workflow",
    }

    DEFAULT_FEATURES = {
        "web_application": ["User Authentication", "Dashboard", "Admin Panel", "Responsive UI"],
        "mobile_app": ["User Authentication", "Mobile Responsive", "Push Notifications", "Dashboard"],
        "api_development": ["API Integration", "Role-based Access", "Reporting"],
        "data_analytics": ["Dashboard", "Reporting", "Analytics Dashboard"],
        "ai_ml_solution": ["Analytics Dashboard", "API Integration", "Admin Panel"],
    }

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key

    def generate_proposal(self, client_requirements: Dict[str, Any]) -> Dict[str, Any]:
        requirements = self.normalize_requirements(client_requirements)
        pricing = self._calculate_pricing(requirements)
        timeline = self._build_timeline(requirements)
        scope_control = self._build_scope_control(requirements, pricing)
        risks = self._build_risks(requirements)

        proposal = {
            "client_name": requirements.get("client_name", "Client"),
            "project_title": requirements.get("project_title", "Discovery Project"),
            "date_generated": datetime.now().isoformat(),
            "status": "draft",
            "requirements": requirements,
            "executive_summary": self._build_executive_summary(requirements, pricing, timeline),
            "project_scope": self._build_scope(requirements),
            "technical_approach": self._build_technical_approach(requirements),
            "timeline_and_milestones": timeline,
            "pricing": pricing,
            "team_structure": self._build_team(requirements),
            "risk_assessment": risks,
            "scope_control": scope_control,
        }
        proposal["proposal_content"] = self._build_full_content(proposal)
        return proposal

    def normalize_requirements(self, requirements: Dict[str, Any]) -> Dict[str, Any]:
        normalized = dict(requirements)
        client_request = (normalized.get("client_request") or "").strip()
        combined_text = " ".join(
            str(value)
            for value in [
                client_request,
                normalized.get("project_title", ""),
                normalized.get("project_type", ""),
                normalized.get("tech_requirements", ""),
                normalized.get("business_goals", ""),
                normalized.get("budget", ""),
                normalized.get("timeline", ""),
            ]
            if value
        ).lower()

        normalized["features"] = self._normalize_list(normalized.get("features"))
        normalized["tech_requirements"] = self._normalize_list(normalized.get("tech_requirements"))
        normalized["business_goals"] = self._normalize_list(normalized.get("business_goals"))

        if not normalized.get("project_type"):
            normalized["project_type"] = self._infer_project_type(combined_text)

        if not normalized["features"]:
            normalized["features"] = self._infer_features(combined_text, normalized["project_type"])

        if not normalized["tech_requirements"]:
            normalized["tech_requirements"] = self._infer_tech_stack(normalized["project_type"], combined_text)

        if not normalized["business_goals"]:
            normalized["business_goals"] = self._infer_business_goals(combined_text, normalized["project_type"])

        if not normalized.get("complexity"):
            normalized["complexity"] = self._infer_complexity(combined_text, normalized["features"])

        if not normalized.get("timeline"):
            normalized["timeline"] = self._infer_timeline(combined_text, normalized["complexity"])

        if not normalized.get("budget"):
            normalized["budget"] = self._infer_budget(normalized["complexity"], len(normalized["features"]))

        normalized["delivery_assumptions"] = self._build_assumptions(normalized)
        normalized["scope_boundaries"] = self._build_scope_boundaries(normalized)
        normalized["client_request"] = client_request
        return normalized

    def _normalize_list(self, value: Any) -> List[str]:
        if not value:
            return []
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        if isinstance(value, str):
            stripped = value.strip()
            if not stripped:
                return []
            try:
                parsed = json.loads(stripped)
                if isinstance(parsed, list):
                    return [str(item).strip() for item in parsed if str(item).strip()]
            except json.JSONDecodeError:
                pass
            return [item.strip() for item in stripped.split(",") if item.strip()]
        return [str(value).strip()]

    def _infer_project_type(self, combined_text: str) -> str:
        scores = {project_type: 0 for project_type in self.PROJECT_TYPE_KEYWORDS}
        for project_type, keywords in self.PROJECT_TYPE_KEYWORDS.items():
            for keyword in keywords:
                if keyword in combined_text:
                    scores[project_type] += 1

        if re.search(r"\bapp\b", combined_text):
            scores["mobile_app"] += 1

        best_type = max(scores, key=scores.get)
        if scores[best_type] > 0:
            return best_type
        return "web_application"

    def _infer_features(self, combined_text: str, project_type: str) -> List[str]:
        features = []
        for keyword, feature in self.FEATURE_MAP.items():
            if keyword in combined_text and feature not in features:
                features.append(feature)

        if not features:
            features.extend(self.DEFAULT_FEATURES.get(project_type, self.DEFAULT_FEATURES["web_application"]))
        else:
            defaults = self.DEFAULT_FEATURES.get(project_type, [])
            for default_feature in defaults:
                if len(features) >= 6:
                    break
                if default_feature not in features:
                    features.append(default_feature)

        return features[:6]

    def _infer_tech_stack(self, project_type: str, combined_text: str) -> List[str]:
        stack = []
        if "react" in combined_text:
            stack.append("React")
        if "python" in combined_text:
            stack.append("Python")
        if "aws" in combined_text:
            stack.append("AWS")
        if "postgres" in combined_text:
            stack.append("PostgreSQL")

        defaults = {
            "web_application": ["React", "Flask", "PostgreSQL"],
            "mobile_app": ["React Native", "Flask API", "PostgreSQL"],
            "api_development": ["FastAPI", "PostgreSQL", "Redis"],
            "data_analytics": ["Python", "Pandas", "PostgreSQL"],
            "ai_ml_solution": ["Python", "OpenAI API", "Vector Store"],
        }
        for item in defaults.get(project_type, ["Flask", "PostgreSQL"]):
            if item not in stack:
                stack.append(item)
        return stack[:4]

    def _infer_business_goals(self, combined_text: str, project_type: str) -> List[str]:
        goals = []
        goal_keywords = {
            "automate": "Automate manual workflows",
            "faster": "Reduce turnaround time",
            "scale": "Support growth without linear headcount increase",
            "retention": "Improve customer retention",
            "revenue": "Increase revenue conversion",
            "launch": "Reach a production launch quickly",
            "track": "Improve operational visibility",
        }
        for keyword, goal in goal_keywords.items():
            if keyword in combined_text and goal not in goals:
                goals.append(goal)

        if not goals:
            defaults = {
                "web_application": "Launch a client-ready digital product with measurable business value",
                "mobile_app": "Deliver a mobile experience that improves engagement and retention",
                "api_development": "Create reliable integrations and reduce manual data handling",
                "data_analytics": "Improve reporting speed and decision-making accuracy",
                "ai_ml_solution": "Use AI to reduce manual effort and improve response quality",
            }
            goals.append(defaults.get(project_type, "Deliver a structured first release with clear ROI"))
        return goals[:3]

    def _infer_complexity(self, combined_text: str, features: List[str]) -> str:
        complex_keywords = ["ai", "real-time", "machine learning", "multi-tenant", "integration", "telemedicine"]
        medium_keywords = ["dashboard", "payment", "inventory", "analytics", "approval", "booking"]

        if any(keyword in combined_text for keyword in complex_keywords) or len(features) >= 6:
            return "complex"
        if any(keyword in combined_text for keyword in medium_keywords) or len(features) >= 4:
            return "medium"
        return "simple"

    def _infer_timeline(self, combined_text: str, complexity: str) -> str:
        match = re.search(r"(\d+)\s*(day|days|week|weeks|month|months)", combined_text)
        if match:
            return f"{match.group(1)} {match.group(2)}"
        if "urgent" in combined_text or "rush" in combined_text or "asap" in combined_text:
            return "rush"
        defaults = {"simple": "4-6 weeks", "medium": "8-10 weeks", "complex": "12-16 weeks"}
        return defaults.get(complexity, "8-10 weeks")

    def _infer_budget(self, complexity: str, feature_count: int) -> str:
        if complexity == "complex" or feature_count >= 6:
            return "5lakh-10lakh"
        if complexity == "medium" or feature_count >= 4:
            return "3lakh-5lakh"
        return "1lakh-3lakh"

    def _build_assumptions(self, requirements: Dict[str, Any]) -> List[str]:
        assumptions = [
            "Discovery will validate workflow details before development starts.",
            "One primary stakeholder will provide approvals within two business days.",
            "Content, branding, and policy copy will be supplied by the client unless separately scoped.",
        ]
        if not requirements.get("client_request"):
            assumptions.append("Ambiguous business rules will be resolved during kickoff and converted into written acceptance criteria.")
        return assumptions

    def _build_scope_boundaries(self, requirements: Dict[str, Any]) -> Dict[str, List[str]]:
        in_scope = [
            "Discovery and requirements clarification",
            "Delivery of the agreed MVP features",
            "Testing, launch support, and handover documentation",
        ]
        for feature in requirements.get("features", [])[:4]:
            if feature not in in_scope:
                in_scope.append(feature)

        out_of_scope = [
            "Net-new features requested after sign-off without change approval",
            "Third-party licensing fees and usage-based SaaS costs",
            "Ongoing support beyond initial launch stabilization",
        ]
        return {"in_scope": in_scope[:6], "out_of_scope": out_of_scope}

    def _build_executive_summary(self, requirements: Dict[str, Any], pricing: Dict[str, Any], timeline: Dict[str, Any]) -> str:
        goal = requirements["business_goals"][0] if requirements["business_goals"] else "solve the main business need"
        feature_text = ", ".join(requirements["features"][:3])
        return (
            f"We will build a simple first version of {requirements['project_title']} to help {goal.lower()}. "
            f"This version focuses on {feature_text}. "
            f"The estimated budget is INR {pricing['total_price']:,} and the expected timeline is {timeline['summary']}."
        )

    def _build_scope(self, requirements: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "deliverables": [
                "A clear agreed feature list",
                "A working first version of the product",
                "Testing and launch support",
            ],
            "key_features": requirements.get("features", []),
            "assumptions": requirements.get("delivery_assumptions", []),
            "boundaries": requirements.get("scope_boundaries", {}),
        }

    def _build_technical_approach(self, requirements: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "recommended_stack": requirements.get("tech_requirements", []),
            "delivery_model": "We first confirm the idea, then build it, test it, and launch it.",
            "ai_interpretation_strategy": [
                "Turn vague requests into clear assumptions",
                "Choose a sensible first version of the product",
                "Pause for review instead of quietly adding extra work",
            ],
            "quality_controls": [
                "Simple milestone approvals",
                "Review demos before the next step",
                "Track any new requests against the original scope",
            ],
        }

    def _build_timeline(self, requirements: Dict[str, Any]) -> Dict[str, Any]:
        complexity_weeks = {"simple": 6, "medium": 10, "complex": 16}
        total_weeks = complexity_weeks.get(requirements.get("complexity", "medium"), 10)
        milestones = [
            {"name": "Discovery and scope baseline", "week": 1},
            {"name": "Design and architecture sign-off", "week": max(2, total_weeks // 4)},
            {"name": "MVP feature completion", "week": max(4, total_weeks // 2)},
            {"name": "QA, launch prep, and handover", "week": total_weeks},
        ]
        return {
            "summary": requirements.get("timeline", f"{total_weeks} weeks"),
            "total_weeks": total_weeks,
            "milestones": milestones,
        }

    def _build_team(self, requirements: Dict[str, Any]) -> List[Dict[str, str]]:
        team = [
            {"role": "Project Lead", "focus": "Discovery, delivery governance, stakeholder communication"},
            {"role": "Product Engineer", "focus": "Core feature implementation and integrations"},
            {"role": "QA Engineer", "focus": "Regression coverage and launch readiness"},
        ]
        if requirements.get("complexity") in {"medium", "complex"}:
            team.append({"role": "UI/UX Designer", "focus": "Workflow design and usability validation"})
        if requirements.get("project_type") in {"ai_ml_solution", "data_analytics"}:
            team.append({"role": "AI/Data Specialist", "focus": "Model behavior, analytics, and data validation"})
        return team

    def _build_risks(self, requirements: Dict[str, Any]) -> List[Dict[str, str]]:
        risks = [
            {
                "name": "Vague requirement interpretation",
                "impact": "medium",
                "mitigation": "Convert uncertain requirements into documented assumptions and validate them during kickoff.",
            },
            {
                "name": "Scope creep after MVP approval",
                "impact": "high",
                "mitigation": "Route new asks through formal change control with cost and timeline impact.",
            },
        ]
        if requirements.get("timeline") == "rush":
            risks.append(
                {
                    "name": "Compressed delivery window",
                    "impact": "high",
                    "mitigation": "Prioritize MVP scope and defer non-essential enhancements to later phases.",
                }
            )
        return risks

    def _build_scope_control(self, requirements: Dict[str, Any], pricing: Dict[str, Any]) -> Dict[str, Any]:
        contingency = max(25000, int(pricing["total_price"] * 0.1))
        return {
            "baseline_scope": requirements.get("scope_boundaries", {}),
            "change_threshold_percent": 15,
            "change_policy": [
                "If a new request changes the agreed feature list, we review it first.",
                "If the change is large, timeline and budget are updated before approval.",
                "Unclear requests are clarified before they become part of the project.",
            ],
            "contingency_budget_inr": contingency,
        }

    def _calculate_pricing(self, requirements: Dict[str, Any]) -> Dict[str, Any]:
        base_price = 50000
        feature_multiplier = len(requirements.get("features", [])) * 0.18
        complexity_multiplier = {"simple": 1.0, "medium": 1.6, "complex": 2.4}.get(
            requirements.get("complexity", "medium"),
            1.6,
        )
        rush_multiplier = 1.3 if requirements.get("timeline", "").lower() == "rush" else 1.0
        total_price = int(base_price * (1 + feature_multiplier) * complexity_multiplier * rush_multiplier)
        return {
            "base_price": base_price,
            "total_price": total_price,
            "price_breakdown": {
                "discovery_and_planning": int(total_price * 0.15),
                "design_and_build": int(total_price * 0.55),
                "qa_and_launch": int(total_price * 0.2),
                "project_management": int(total_price * 0.1),
            },
            "currency": "INR",
        }

    def _build_full_content(self, proposal: Dict[str, Any]) -> str:
        pricing = proposal["pricing"]
        scope = proposal["project_scope"]
        milestones = proposal["timeline_and_milestones"]["milestones"]
        return "\n".join(
            [
                "Executive Summary",
                proposal["executive_summary"],
                "",
                "Scope",
                f"In scope: {', '.join(scope['boundaries']['in_scope'])}",
                f"Out of scope: {', '.join(scope['boundaries']['out_of_scope'])}",
                "",
                "Timeline",
                ", ".join(f"{item['name']} (week {item['week']})" for item in milestones),
                "",
                "Pricing",
                f"Total: INR {pricing['total_price']:,}",
            ]
        )

    def save_proposal(self, proposal: Dict[str, Any], filename: str | None = None) -> str:
        """Compatibility method retained for callers that still expect a filename."""
        if not filename:
            filename = f"proposal_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        return filename
