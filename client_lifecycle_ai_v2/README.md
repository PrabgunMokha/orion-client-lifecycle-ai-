# ⚡ Orion — Client Lifecycle Intelligence (v2)

> AI-powered system that automates the full client lifecycle: requirement intake → proposal generation → project planning → scope control.

---

## What's New in v2

| Area | v1 | v2 (Orion) |
|------|----|----|
| **Design** | Bootstrap boilerplate | Custom dark-mode design system (Syne + DM Sans) |
| **Brand** | Generic "Client Lifecycle AI" | Orion — coherent product identity |
| **Homepage** | Generic feature cards | Flow diagram + live scope demo section |
| **Intake form** | Basic form on single page | Sidebar step tracker + live price estimator |
| **Loading UX** | Page reload | Animated loading overlay with live step feedback |
| **Features** | 12 feature chips | 16 feature chips with better categorisation |
| **Complexity** | Dropdown | Visual 3-option card selector |
| **Estimate** | Static | Live INR estimate updates as you fill the form |

---

## Architecture

```
client_lifecycle_ai_v2/
├── templates/
│   ├── index.html          ← Landing page (redesigned)
│   └── new_client.html     ← Intake form (redesigned)
├── src/
│   ├── main_app.py         ← Flask app (updated template path)
│   ├── proposal_generator.py
│   ├── project_planner.py
│   ├── scope_monitor.py
│   ├── api_endpoints.py
│   └── api_endpoints_extended.py
├── data/
│   └── clients.json
└── requirements.txt
```

## How to Run

```bash
cd src
pip install -r ../requirements.txt
python main_app.py
```

App runs at `http://localhost:5000`

---

## The 3 Core Modules

### 1. AI Proposal Generator
- Parses structured client requirements
- Calls Claude/GPT to generate: executive summary, scope, tech approach, timeline, pricing, team, risks
- Dynamic pricing: base ₹50K × complexity multiplier × feature multiplier × rush multiplier

### 2. Smart Project Planner
- Auto-generates tasks by project type (web, mobile, API…)
- Estimates effort per feature using keyword-based complexity mapping
- Critical path, milestones, resource allocation — all automatic

### 3. Scope Monitor
- Diffs original requirements vs current state
- Fires alerts when variance exceeds 20% threshold
- Categorises changes by type (new feature, modification, removal) and impact (low → critical)
- Generates formal change-approval reports

---

Built with Flask + Claude AI
