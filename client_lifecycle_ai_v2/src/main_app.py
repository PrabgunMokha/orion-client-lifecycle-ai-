from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import json
import os

from api_endpoints import api_bp
from api_endpoints_extended import extended_api_bp
from proposal_generator import ProposalGenerator
from project_planner import ProjectPlanner
from scope_monitor import ScopeMonitor
from lead_intelligence import LeadIntelligence


proposal_gen = ProposalGenerator(api_key=os.getenv("OPENAI_API_KEY"))
project_planner = ProjectPlanner()
scope_monitor = ScopeMonitor()
lead_intel = LeadIntelligence()

app = Flask(__name__, template_folder="../templates")
app.secret_key = os.getenv("SECRET_KEY", "orion-local-demo")

app.register_blueprint(api_bp)
app.register_blueprint(extended_api_bp)

current_proposal = None
current_project_plan = None
current_scope_report = None


def _parse_multivalue_field(raw_value: str | None):
    if not raw_value:
        return []
    raw_value = raw_value.strip()
    if not raw_value:
        return []
    try:
        parsed = json.loads(raw_value)
        if isinstance(parsed, list):
            return [str(item).strip() for item in parsed if str(item).strip()]
    except json.JSONDecodeError:
        pass
    return [item.strip() for item in raw_value.split(",") if item.strip()]


def _build_client_data(form):
    return {
        "client_name": form.get("client_name", "").strip() or "Client",
        "project_title": form.get("project_title", "").strip() or "Discovery Project",
        "project_type": form.get("project_type", "").strip(),
        "budget": form.get("budget", "").strip(),
        "timeline": form.get("timeline", "").strip(),
        "complexity": form.get("complexity", "").strip(),
        "features": _parse_multivalue_field(form.get("features")),
        "tech_requirements": _parse_multivalue_field(form.get("tech_requirements")),
        "business_goals": _parse_multivalue_field(form.get("business_goals")),
        "client_request": form.get("client_request", "").strip(),
    }


def _generate_client_package(client_data):
    proposal = proposal_gen.generate_proposal(client_data)
    project_plan = project_planner.create_project_plan(proposal)
    scope_monitor.initialize_scope(project_plan)
    scope_report = scope_monitor.generate_scope_report(
        project_plan.get("requirements", {}),
        project_plan.get("tasks", []),
    )
    return proposal, project_plan, scope_report


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/new_client", methods=["GET", "POST"])
def new_client():
    global current_proposal, current_project_plan, current_scope_report

    if request.method == "POST":
        try:
            client_data = _build_client_data(request.form)
            proposal, project_plan, scope_report = _generate_client_package(client_data)

            current_proposal = proposal
            current_project_plan = project_plan
            current_scope_report = scope_report

            return render_template(
                "proposal.html",
                proposal=proposal,
                project_plan=project_plan,
                scope_report=scope_report,
            )
        except Exception as exc:
            flash(f"Error generating proposal: {exc}", "error")
            return redirect(url_for("new_client"))

    return render_template("new_client.html")


@app.route("/api/generate-client-package", methods=["POST"])
def generate_client_package():
    global current_proposal, current_project_plan, current_scope_report

    try:
        client_data = request.get_json() or {}
        proposal, project_plan, scope_report = _generate_client_package(client_data)
        current_proposal = proposal
        current_project_plan = project_plan
        current_scope_report = scope_report

        return jsonify(
            {
                "success": True,
                "proposal": proposal,
                "project_plan": project_plan,
                "scope_report": scope_report,
            }
        )
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


@app.route("/generate_proposal")
def generate_proposal():
    if current_proposal is None:
        flash("No proposal is available yet. Start with a new client intake.", "error")
        return redirect(url_for("new_client"))
    return render_template(
        "proposal.html",
        proposal=current_proposal,
        project_plan=current_project_plan,
        scope_report=current_scope_report,
    )


@app.route("/create_project_plan")
def create_project_plan():
    if current_project_plan is None:
        flash("No project plan found. Generate a proposal first.", "error")
        return redirect(url_for("new_client"))
    return render_template("project_plan.html", project_plan=current_project_plan, proposal=current_proposal)


@app.route("/scope_monitor")
def scope_monitor_page():
    if current_scope_report is None:
        flash("No scope baseline found. Generate a proposal first.", "error")
        return redirect(url_for("new_client"))
    return render_template("scope_monitor.html", scope_report=current_scope_report, proposal=current_proposal)


@app.route("/api/update_scope", methods=["POST"])
def update_scope():
    try:
        data = request.get_json() or {}
        current_requirements = data.get("requirements", {})
        current_tasks = data.get("tasks", [])
        changes = scope_monitor.detect_scope_changes(current_requirements, current_tasks)
        variance = scope_monitor.calculate_scope_variance(current_tasks)
        return jsonify(
            {
                "success": True,
                "changes": changes,
                "variance": variance,
                "alert_needed": not variance.get("is_within_threshold", True),
            }
        )
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


@app.route("/dashboard")
def dashboard():
    return render_template(
        "dashboard.html",
        proposal=current_proposal,
        project_plan=current_project_plan,
        scope_report=current_scope_report,
    )


@app.route("/clients")
def clients_list():
    clients = []
    if current_proposal:
        clients.append(current_proposal.get("requirements", {}))
    return render_template("clients.html", clients=clients)


@app.route("/proposals")
def proposals_list():
    proposals = [current_proposal] if current_proposal else []
    return render_template("proposals.html", proposals=proposals)


@app.route("/projects")
def projects_list():
    projects = [current_project_plan] if current_project_plan else []
    return render_template("projects.html", projects=projects)


@app.route("/lead_intelligence")
def lead_intelligence():
    # Mock data for demonstration
    mock_leads = [
        {"name": "TechFlow Systems", "score": 92, "status": "Hot", "status_class": "status-hot", "last_interaction": "2h ago"},
        {"name": "Nexus Retail", "score": 74, "status": "Warm", "status_class": "status-warm", "last_interaction": "1d ago"},
        {"name": "Global Health Co", "score": 45, "status": "Cold", "status_class": "status-cold", "last_interaction": "3d ago"},
        {"name": "CloudNine SaaS", "score": 88, "status": "Hot", "status_class": "status-hot", "last_interaction": "5h ago"},
    ]
    
    mock_interactions = [
        {"type": "Call", "date": "2024-05-10 14:00", "notes": "Discussed scalability and AWS integration. Client asked about enterprise pricing."},
        {"type": "Field Visit", "date": "2024-05-08 11:30", "notes": "Met with CTO. Highly impressed with the demo. Main concern is migration timeline."},
        {"type": "Proposal Sent", "date": "2024-05-07 09:00", "notes": "Sent version 1.2 with updated security module pricing."},
        {"type": "Call", "date": "2024-05-05 16:20", "notes": "Initial discovery call. Identified key pain points in current manual workflow."},
    ]
    
    # In a real app, we would fetch lead data and call lead_intel.analyze_interactions
    analysis = lead_intel.analyze_interactions(mock_interactions)
    
    # Correlation analysis
    correlation = lead_intel.correlate_with_closed_deals(mock_interactions, [])
    
    timeline = [
        {"date": "May 10", "type": "Telephone Log", "title": "Scalability Deep Dive", "notes": "Lead focused on edge cases for high-traffic scenarios. Tone was affirmative.", "color": "var(--accent)"},
        {"date": "May 08", "type": "Field Visit", "title": "On-site Workshop", "notes": "Client stakeholders showed high engagement. Discussed integration with legacy ERP.", "color": "var(--accent3)"},
        {"date": "May 07", "type": "Proposal", "title": "Proposal v1.2 Sent", "notes": "Comprehensive proposal including technical architecture and 12-month roadmap.", "color": "var(--accent2)"},
        {"date": "May 05", "type": "Discovery", "title": "Initial Requirements", "notes": "Identified core needs: Automation, Security, and Real-time Analytics.", "color": "var(--muted)"},
    ]
    
    return render_template(
        "lead_intelligence.html",
        leads=mock_leads,
        analysis=analysis,
        timeline=timeline,
        correlation=correlation
    )


if __name__ == "__main__":
    print("Client Lifecycle AI System starting on http://localhost:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)
