from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
import json
import uuid
from typing import Dict, List, Any

api_bp = Blueprint('api', __name__, url_prefix='/api')

# In-memory storage for demo (in production, use database)
clients_db = {}
proposals_db = {}
projects_db = {}
analytics_db = {}
notifications_db = {}
workflows_db = {}
feedback_db = {}

@api_bp.route('/clients', methods=['GET', 'POST'])
def manage_clients():
    """Advanced client management endpoints"""
    if request.method == 'GET':
        # Get all clients with filtering
        filter_status = request.args.get('status')
        filter_type = request.args.get('project_type')
        
        clients = list(clients_db.values())
        
        if filter_status:
            clients = [c for c in clients if c.get('status') == filter_status]
        if filter_type:
            clients = [c for c in clients if c.get('project_type') == filter_type]
        
        return jsonify({
            'success': True,
            'data': clients,
            'total': len(clients),
            'filters': {'status': filter_status, 'project_type': filter_type}
        })
    
    elif request.method == 'POST':
        # Create new client with advanced validation
        data = request.get_json()
        
        # Validation
        required_fields = ['client_name', 'project_title', 'project_type']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f'Missing required field: {field}'
                }), 400
        
        # Create client
        client_id = str(uuid.uuid4())
        client = {
            'id': client_id,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'status': 'lead',
            'priority': data.get('priority', 'medium'),
            'assigned_to': data.get('assigned_to'),
            'tags': data.get('tags', []),
            'custom_fields': data.get('custom_fields', {}),
            **data
        }
        
        clients_db[client_id] = client
        
        # Trigger workflow
        trigger_workflow('client_created', client)
        
        return jsonify({
            'success': True,
            'data': client,
            'message': 'Client created successfully'
        }), 201

@api_bp.route('/clients/<client_id>', methods=['GET', 'PUT', 'DELETE'])
def manage_client(client_id):
    """Individual client operations"""
    if client_id not in clients_db:
        return jsonify({'success': False, 'error': 'Client not found'}), 404
    
    if request.method == 'GET':
        client = clients_db[client_id]
        
        # Add related data
        client['proposals'] = [p for p in proposals_db.values() if p.get('client_id') == client_id]
        client['projects'] = [p for p in projects_db.values() if p.get('client_id') == client_id]
        client['feedback'] = [f for f in feedback_db.values() if f.get('client_id') == client_id]
        
        return jsonify({'success': True, 'data': client})
    
    elif request.method == 'PUT':
        data = request.get_json()
        client = clients_db[client_id]
        
        # Update client
        client.update(data)
        client['updated_at'] = datetime.now().isoformat()
        
        # Log change
        log_client_change(client_id, 'updated', data)
        
        return jsonify({'success': True, 'data': client})
    
    elif request.method == 'DELETE':
        # Soft delete
        clients_db[client_id]['status'] = 'deleted'
        clients_db[client_id]['deleted_at'] = datetime.now().isoformat()
        
        return jsonify({'success': True, 'message': 'Client deleted'})

@api_bp.route('/proposals', methods=['GET', 'POST'])
def manage_proposals():
    """Advanced proposal management"""
    if request.method == 'GET':
        # Get proposals with advanced filtering
        client_id = request.args.get('client_id')
        status = request.args.get('status')
        
        proposals = list(proposals_db.values())
        
        if client_id:
            proposals = [p for p in proposals if p.get('client_id') == client_id]
        if status:
            proposals = [p for p in proposals if p.get('status') == status]
        
        return jsonify({
            'success': True,
            'data': proposals,
            'total': len(proposals)
        })
    
    elif request.method == 'POST':
        data = request.get_json()
        
        proposal_id = str(uuid.uuid4())
        proposal = {
            'id': proposal_id,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'status': 'draft',
            'version': 1,
            'approval_status': 'pending',
            'sent_at': None,
            'approved_at': None,
            'rejected_at': None,
            **data
        }
        
        proposals_db[proposal_id] = proposal
        
        return jsonify({
            'success': True,
            'data': proposal,
            'message': 'Proposal created successfully'
        }), 201

@api_bp.route('/proposals/<proposal_id>/send', methods=['POST'])
def send_proposal(proposal_id):
    """Send proposal to client"""
    if proposal_id not in proposals_db:
        return jsonify({'success': False, 'error': 'Proposal not found'}), 404
    
    proposal = proposals_db[proposal_id]
    proposal['status'] = 'sent'
    proposal['sent_at'] = datetime.now().isoformat()
    
    # Create notification
    create_notification(
        'proposal_sent',
        f"Proposal {proposal_id} sent to client",
        proposal.get('client_id')
    )
    
    return jsonify({'success': True, 'data': proposal})

@api_bp.route('/projects', methods=['GET', 'POST'])
def manage_projects():
    """Project management with advanced features"""
    if request.method == 'GET':
        projects = list(projects_db.values())
        
        # Add progress calculation
        for project in projects:
            tasks = project.get('tasks', [])
            completed_tasks = [t for t in tasks if t.get('status') == 'completed']
            project['progress'] = len(completed_tasks) / len(tasks) * 100 if tasks else 0
        
        return jsonify({
            'success': True,
            'data': projects,
            'total': len(projects)
        })
    
    elif request.method == 'POST':
        data = request.get_json()
        
        project_id = str(uuid.uuid4())
        project = {
            'id': project_id,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'status': 'planning',
            'progress': 0,
            'team_members': [],
            'milestones': [],
            'risks': [],
            **data
        }
        
        projects_db[project_id] = project
        
        return jsonify({
            'success': True,
            'data': project,
            'message': 'Project created successfully'
        }), 201

@api_bp.route('/projects/<project_id>/tasks', methods=['GET', 'POST'])
def manage_project_tasks(project_id):
    """Task management for projects"""
    if project_id not in projects_db:
        return jsonify({'success': False, 'error': 'Project not found'}), 404
    
    if request.method == 'GET':
        project = projects_db[project_id]
        return jsonify({
            'success': True,
            'data': project.get('tasks', []),
            'project_id': project_id
        })
    
    elif request.method == 'POST':
        data = request.get_json()
        project = projects_db[project_id]
        
        task = {
            'id': str(uuid.uuid4()),
            'created_at': datetime.now().isoformat(),
            'status': 'todo',
            'assigned_to': None,
            'time_logged': 0,
            'comments': [],
            **data
        }
        
        if 'tasks' not in project:
            project['tasks'] = []
        
        project['tasks'].append(task)
        project['updated_at'] = datetime.now().isoformat()
        
        return jsonify({
            'success': True,
            'data': task,
            'message': 'Task created successfully'
        }), 201

@api_bp.route('/analytics', methods=['GET'])
def get_analytics():
    """Comprehensive analytics endpoint"""
    # Calculate metrics
    total_clients = len(clients_db)
    total_proposals = len(proposals_db)
    total_projects = len(projects_db)
    
    # Status breakdowns
    client_status_breakdown = {}
    for client in clients_db.values():
        status = client.get('status', 'unknown')
        client_status_breakdown[status] = client_status_breakdown.get(status, 0) + 1
    
    proposal_status_breakdown = {}
    for proposal in proposals_db.values():
        status = proposal.get('status', 'unknown')
        proposal_status_breakdown[status] = proposal_status_breakdown.get(status, 0) + 1
    
    # Revenue calculations
    approved_proposals = [p for p in proposals_db.values() if p.get('approval_status') == 'approved']
    total_revenue = sum(p.get('pricing', {}).get('total_price', 0) for p in approved_proposals)
    
    # Timeline metrics
    avg_proposal_time = calculate_average_proposal_time()
    project_completion_rate = calculate_project_completion_rate()
    
    analytics = {
        'overview': {
            'total_clients': total_clients,
            'total_proposals': total_proposals,
            'total_projects': total_projects,
            'total_revenue': total_revenue
        },
        'breakdowns': {
            'client_status': client_status_breakdown,
            'proposal_status': proposal_status_breakdown
        },
        'metrics': {
            'avg_proposal_time_hours': avg_proposal_time,
            'project_completion_rate': project_completion_rate,
            'client_conversion_rate': calculate_conversion_rate()
        },
        'recent_activity': get_recent_activity(),
        'generated_at': datetime.now().isoformat()
    }
    
    return jsonify({'success': True, 'data': analytics})

@api_bp.route('/notifications', methods=['GET', 'POST'])
def manage_notifications():
    """Notification system"""
    if request.method == 'GET':
        user_id = request.args.get('user_id')
        unread_only = request.args.get('unread_only', 'false').lower() == 'true'
        
        notifications = list(notifications_db.values())
        
        if user_id:
            notifications = [n for n in notifications if n.get('user_id') == user_id]
        if unread_only:
            notifications = [n for n in notifications if not n.get('read', False)]
        
        return jsonify({
            'success': True,
            'data': notifications,
            'unread_count': len([n for n in notifications if not n.get('read', False)])
        })
    
    elif request.method == 'POST':
        data = request.get_json()
        
        notification = {
            'id': str(uuid.uuid4()),
            'created_at': datetime.now().isoformat(),
            'read': False,
            **data
        }
        
        notifications_db[notification['id']] = notification
        
        return jsonify({
            'success': True,
            'data': notification,
            'message': 'Notification created'
        }), 201

@api_bp.route('/notifications/<notification_id>/read', methods=['PUT'])
def mark_notification_read(notification_id):
    """Mark notification as read"""
    if notification_id not in notifications_db:
        return jsonify({'success': False, 'error': 'Notification not found'}), 404
    
    notifications_db[notification_id]['read'] = True
    notifications_db[notification_id]['read_at'] = datetime.now().isoformat()
    
    return jsonify({'success': True, 'message': 'Notification marked as read'})

@api_bp.route('/workflows', methods=['GET', 'POST'])
def manage_workflows():
    """Workflow automation engine"""
    if request.method == 'GET':
        workflows = list(workflows_db.values())
        return jsonify({'success': True, 'data': workflows})
    
    elif request.method == 'POST':
        data = request.get_json()
        
        workflow = {
            'id': str(uuid.uuid4()),
            'created_at': datetime.now().isoformat(),
            'active': True,
            'executions': [],
            **data
        }
        
        workflows_db[workflow['id']] = workflow
        
        return jsonify({
            'success': True,
            'data': workflow,
            'message': 'Workflow created'
        }), 201

@api_bp.route('/feedback', methods=['GET', 'POST'])
def manage_feedback():
    """Client feedback system"""
    if request.method == 'GET':
        client_id = request.args.get('client_id')
        project_id = request.args.get('project_id')
        
        feedback = list(feedback_db.values())
        
        if client_id:
            feedback = [f for f in feedback if f.get('client_id') == client_id]
        if project_id:
            feedback = [f for f in feedback if f.get('project_id') == project_id]
        
        return jsonify({'success': True, 'data': feedback})
    
    elif request.method == 'POST':
        data = request.get_json()
        
        feedback_item = {
            'id': str(uuid.uuid4()),
            'created_at': datetime.now().isoformat(),
            'status': 'new',
            **data
        }
        
        feedback_db[feedback_item['id']] = feedback_item
        
        # Trigger feedback workflow
        trigger_workflow('feedback_received', feedback_item)
        
        return jsonify({
            'success': True,
            'data': feedback_item,
            'message': 'Feedback submitted'
        }), 201

@api_bp.route('/collaboration/rooms', methods=['GET', 'POST'])
def manage_collaboration_rooms():
    """Real-time collaboration rooms"""
    if request.method == 'GET':
        rooms = [
            {
                'id': 'room-1',
                'name': 'Project Alpha Discussion',
                'type': 'project',
                'participants': 3,
                'last_activity': datetime.now().isoformat(),
                'project_id': 'proj-1'
            },
            {
                'id': 'room-2', 
                'name': 'Client Beta Review',
                'type': 'client',
                'participants': 5,
                'last_activity': datetime.now().isoformat(),
                'client_id': 'client-2'
            }
        ]
        
        return jsonify({'success': True, 'data': rooms})
    
    elif request.method == 'POST':
        data = request.get_json()
        
        room = {
            'id': str(uuid.uuid4()),
            'created_at': datetime.now().isoformat(),
            'participants': [],
            'messages': [],
            **data
        }
        
        return jsonify({
            'success': True,
            'data': room,
            'message': 'Collaboration room created'
        }), 201

# Helper functions
def create_notification(type_name: str, message: str, client_id: str = None):
    """Create notification"""
    notification = {
        'id': str(uuid.uuid4()),
        'type': type_name,
        'message': message,
        'client_id': client_id,
        'created_at': datetime.now().isoformat(),
        'read': False
    }
    
    notifications_db[notification['id']] = notification

def trigger_workflow(event_name: str, data: Dict[str, Any]):
    """Trigger workflow automation"""
    workflow = {
        'id': str(uuid.uuid4()),
        'event': event_name,
        'data': data,
        'triggered_at': datetime.now().isoformat(),
        'status': 'triggered'
    }
    
    if 'workflows' not in workflows_db:
        workflows_db['workflows'] = []
    
    workflows_db['workflows'].append(workflow)

def log_client_change(client_id: str, action: str, data: Dict[str, Any]):
    """Log client changes for audit trail"""
    log_entry = {
        'id': str(uuid.uuid4()),
        'client_id': client_id,
        'action': action,
        'data': data,
        'timestamp': datetime.now().isoformat(),
        'user_id': 'system'  # In production, get from auth
    }
    
    # In production, save to audit log table
    print(f"Audit Log: {log_entry}")

def calculate_average_proposal_time() -> float:
    """Calculate average time to create proposals"""
    proposals = list(proposals_db.values())
    if not proposals:
        return 0.0
    
    total_time = 0
    count = 0
    
    for proposal in proposals:
        created = datetime.fromisoformat(proposal.get('created_at', ''))
        sent = proposal.get('sent_at')
        
        if sent:
            sent_time = datetime.fromisoformat(sent)
            time_diff = (sent_time - created).total_seconds() / 3600  # Convert to hours
            total_time += time_diff
            count += 1
    
    return total_time / count if count > 0 else 0.0

def calculate_project_completion_rate() -> float:
    """Calculate project completion rate"""
    projects = list(projects_db.values())
    if not projects:
        return 0.0
    
    completed_projects = [p for p in projects if p.get('status') == 'completed']
    return len(completed_projects) / len(projects) * 100

def calculate_conversion_rate() -> float:
    """Calculate client conversion rate"""
    clients = list(clients_db.values())
    if not clients:
        return 0.0
    
    converted_clients = [c for c in clients if c.get('status') in ['active', 'completed']]
    return len(converted_clients) / len(clients) * 100

def get_recent_activity() -> List[Dict[str, Any]]:
    """Get recent activity across all modules"""
    activities = []
    
    # Recent clients
    recent_clients = sorted(
        [c for c in clients_db.values()],
        key=lambda x: x.get('created_at', ''),
        reverse=True
    )[:5]
    
    for client in recent_clients:
        activities.append({
            'type': 'client_created',
            'description': f"New client: {client.get('client_name')}",
            'timestamp': client.get('created_at'),
            'id': client.get('id')
        })
    
    # Recent proposals
    recent_proposals = sorted(
        [p for p in proposals_db.values()],
        key=lambda x: x.get('created_at', ''),
        reverse=True
    )[:5]
    
    for proposal in recent_proposals:
        activities.append({
            'type': 'proposal_created',
            'description': f"Proposal: {proposal.get('title', 'Untitled')}",
            'timestamp': proposal.get('created_at'),
            'id': proposal.get('id')
        })
    
    # Sort by timestamp
    activities.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
    
    return activities[:10]  # Return top 10 activities
