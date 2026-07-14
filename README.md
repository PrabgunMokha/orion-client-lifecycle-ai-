# Orion Client Lifecycle Intelligence

AI-powered system that automates the full client lifecycle: requirement intake → proposal generation → project planning → scope control.

## Overview

Orion is an intelligent client lifecycle management platform that streamlines business operations through automated proposal generation, project planning, and scope monitoring. The system processes client requirements using deterministic algorithms to generate comprehensive deliverables without requiring external AI services.

## Features

- **Proposal Generation**: Automatically generates comprehensive proposals with executive summaries, scope definitions, technical approaches, timelines, pricing, and risk assessments
- **Project Planning**: Creates detailed project plans with automatic task generation, timeline calculations, resource allocation, and milestone definitions
- **Scope Monitoring**: Detects scope changes, calculates variance metrics, generates alerts, and provides change control recommendations
- **Lead Intelligence**: Analyzes lead interactions and provides engagement scoring with actionable insights
- **Deterministic Processing**: Operates offline with intelligent inference capabilities for handling vague client requirements

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

Clone the repository and install dependencies:

```bash
git clone https://github.com/PrabgunMokha/orion-client-lifecycle-ai-.git
cd client_lifecycle_ai_v2/client_lifecycle_ai_v2
pip install -r requirements.txt
```

### Configuration

Create a `.env` file in the `client_lifecycle_ai_v2` directory with the following environment variables:

```env
OPENAI_API_KEY=your_openai_api_key_here
SECRET_KEY=your_secret_key_here
```

### Running the Application

```bash
cd src
python main_app.py
```

The application will be available at `http://localhost:5000`

## Project Structure

```
client_lifecycle_ai_v2/
├── client_lifecycle_ai_v2/
│   ├── src/
│   │   ├── main_app.py              # Flask application entry point
│   │   ├── proposal_generator.py    # Proposal generation logic
│   │   ├── project_planner.py       # Project planning and task management
│   │   ├── scope_monitor.py         # Scope change detection and monitoring
│   │   ├── lead_intelligence.py     # Lead analysis and scoring
│   │   ├── api_endpoints.py         # REST API endpoints
│   │   ├── api_endpoints_extended.py# Extended API functionality
│   │   └── data/                    # Data storage directory
│   ├── templates/
│   │   ├── index.html               # Landing page
│   │   ├── new_client.html          # Client intake form
│   │   ├── proposal.html            # Proposal display
│   │   ├── project_plan.html        # Project plan view
│   │   ├── scope_monitor.html       # Scope monitoring dashboard
│   │   └── dashboard.html           # Main dashboard
│   ├── tests/
│   │   ├── test_vague_request_collection.py
│   │   ├── fixtures/
│   │   └── postman/
│   ├── data/
│   │   └── clients.json
│   ├── requirements.txt             # Python dependencies
│   └── README.md
├── .gitignore
└── README.md
```

## Core Modules

### Proposal Generator

The `ProposalGenerator` class handles:
- Normalizing vague client requirements
- Inferring project types, features, and technology stack
- Calculating dynamic pricing based on complexity
- Building comprehensive proposals with risk assessment

**Key Methods:**
- `generate_proposal(client_requirements)` - Main proposal generation
- `normalize_requirements(requirements)` - Standardizes input data
- `_calculate_pricing(requirements)` - Dynamic pricing calculation

### Project Planner

The `ProjectPlanner` class manages:
- Automatic task generation based on project type
- Timeline calculation with critical path analysis
- Resource allocation and team composition
- Milestone generation and risk identification

**Key Methods:**
- `create_project_plan(proposal)` - Creates full project plan
- `_generate_tasks(requirements)` - Generates task list
- `_calculate_timeline(tasks)` - Calculates project timeline

### Scope Monitor

The `ScopeMonitor` class provides:
- Change detection between original and current scope
- Variance calculation with threshold alerts
- Impact assessment for scope changes
- Change approval workflow tracking

**Key Methods:**
- `initialize_scope(project_plan)` - Sets baseline scope
- `detect_scope_changes(current_requirements, current_tasks)` - Detects changes
- `calculate_scope_variance(current_tasks)` - Calculates variance
- `generate_scope_report(current_requirements, current_tasks)` - Full report

### Lead Intelligence

The `LeadIntelligence` class offers:
- Interaction history analysis
- Engagement scoring
- Pattern correlation with closed deals
- Actionable recommendations

**Key Methods:**
- `analyze_interactions(interactions)` - Analyzes lead interactions
- `correlate_with_closed_deals(interactions, closed_deals)` - Pattern matching

## API Endpoints

### Main Endpoints

- `GET /` - Landing page
- `GET/POST /new_client` - Client intake form
- `POST /api/generate-client-package` - Generate proposal, plan, and scope report
- `GET /generate_proposal` - View generated proposal
- `GET /create_project_plan` - View project plan
- `GET /scope_monitor` - View scope monitoring
- `POST /api/update_scope` - Update scope and detect changes
- `GET /dashboard` - Main dashboard
- `GET /lead_intelligence` - Lead intelligence view

## Testing

Run the test suite:

```bash
cd client_lifecycle_ai_v2
python -m pytest tests/ -v
```

Or run specific test files:

```bash
python tests/test_vague_request_collection.py
```

Postman collections are available in `tests/postman/` for API testing.

## Configuration

### Environment Variables

- `OPENAI_API_KEY` - OpenAI API key for AI-powered features (optional, system works without it)
- `SECRET_KEY` - Flask secret key for session management

### Pricing Configuration

Base pricing is configured in `proposal_generator.py`:
- Base price: ₹50,000
- Feature multiplier: 18% per feature
- Complexity multipliers: Simple (1.0x), Medium (1.6x), Complex (2.4x)
- Rush multiplier: 1.3x for rush projects

## Development

### Adding New Features

1. Add feature logic to appropriate module (proposal_generator, project_planner, etc.)
2. Update templates if UI changes are needed
3. Add tests to `tests/` directory
4. Update this README with new functionality

### Code Style

- Follow PEP 8 guidelines
- Use type hints for function signatures
- Add docstrings for all public methods
- Keep comments in English for maintainability

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Contributing

Contributions are welcome. Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Support

For support, please open an issue in the GitHub repository or contact the maintainers.

## Acknowledgments

- Built with Flask and modern Python practices
- AI integration with OpenAI API
- Design inspired by modern SaaS applications
