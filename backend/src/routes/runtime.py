from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required # Keep for other routes
from src.models.database import db, RuntimeEngine
from src.decorators import admin_required # Import the custom decorator
import uuid

runtime_bp = Blueprint('runtime', __name__)

@runtime_bp.route('/runtime-engines', methods=['GET'])
@jwt_required()
def get_runtime_engines():
    """Get all runtime engines"""
    try:
        engines = RuntimeEngine.query.all()
        return jsonify({
            'success': True,
            'data': [engine.to_dict() for engine in engines]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@runtime_bp.route('/runtime-engines', methods=['POST'])
@jwt_required()
def create_runtime_engine():
    """Create a new runtime engine"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'display_name', 'endpoint_url']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f'{field} is required'
                }), 400
        
        # Check if engine with this name already exists
        existing_engine = RuntimeEngine.query.filter_by(name=data['name']).first()
        if existing_engine:
            return jsonify({
                'success': False,
                'error': 'Runtime engine with this name already exists'
            }), 400
        
        # Create new runtime engine
        engine = RuntimeEngine(
            name=data['name'],
            display_name=data['display_name'],
            description=data.get('description'),
            endpoint_url=data['endpoint_url'],
            capabilities=data.get('capabilities', {}),
            performance_metrics=data.get('performance_metrics', {})
        )
        
        db.session.add(engine)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': engine.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@runtime_bp.route('/runtime-engines/<engine_id>', methods=['GET'])
@jwt_required()
def get_runtime_engine(engine_id):
    """Get a specific runtime engine"""
    try:
        engine = RuntimeEngine.query.get_or_404(engine_id)
        return jsonify({
            'success': True,
            'data': engine.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@runtime_bp.route('/runtime-engines/<engine_id>', methods=['PUT'])
@jwt_required()
def update_runtime_engine(engine_id):
    """Update a runtime engine"""
    try:
        engine = RuntimeEngine.query.get_or_404(engine_id)
        data = request.get_json()
        
        # Update fields
        if 'display_name' in data:
            engine.display_name = data['display_name']
        if 'description' in data:
            engine.description = data['description']
        if 'endpoint_url' in data:
            engine.endpoint_url = data['endpoint_url']
        if 'is_active' in data:
            engine.is_active = data['is_active']
        if 'capabilities' in data:
            engine.capabilities = data['capabilities']
        if 'performance_metrics' in data:
            engine.performance_metrics = data['performance_metrics']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': engine.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@runtime_bp.route('/runtime-engines/<engine_id>/health', methods=['GET'])
@jwt_required()
def check_runtime_engine_health(engine_id):
    """Check the health status of a runtime engine"""
    try:
        engine = RuntimeEngine.query.get_or_404(engine_id)
        
        # TODO: Implement actual health check to the engine endpoint
        # For now, return a mock health status
        health_status = {
            'engine_id': engine.id,
            'name': engine.name,
            'status': 'healthy' if engine.is_active else 'inactive',
            'endpoint': engine.endpoint_url,
            'last_check': '2025-06-01T12:00:00Z',
            'response_time_ms': 150,
            'cpu_usage': 45.2,
            'memory_usage': 67.8,
            'active_workflows': 3
        }
        
        return jsonify({
            'success': True,
            'data': health_status
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@runtime_bp.route('/runtime-engines/<engine_id>/metrics', methods=['GET'])
@jwt_required()
def get_runtime_engine_metrics(engine_id):
    """Get performance metrics for a runtime engine"""
    try:
        engine = RuntimeEngine.query.get_or_404(engine_id)
        
        # TODO: Implement actual metrics collection
        # For now, return mock metrics
        metrics = {
            'engine_id': engine.id,
            'name': engine.name,
            'performance_metrics': engine.performance_metrics or {},
            'current_metrics': {
                'total_executions': 1247,
                'successful_executions': 1198,
                'failed_executions': 49,
                'average_execution_time_ms': 2340,
                'total_tokens_used': 45678,
                'total_cost': 123.45,
                'uptime_percentage': 99.2
            },
            'recent_performance': [
                {'timestamp': '2025-06-01T11:00:00Z', 'execution_time_ms': 2100, 'success': True},
                {'timestamp': '2025-06-01T11:05:00Z', 'execution_time_ms': 2450, 'success': True},
                {'timestamp': '2025-06-01T11:10:00Z', 'execution_time_ms': 1980, 'success': True},
                {'timestamp': '2025-06-01T11:15:00Z', 'execution_time_ms': 2670, 'success': False},
                {'timestamp': '2025-06-01T11:20:00Z', 'execution_time_ms': 2200, 'success': True}
            ]
        }
        
        return jsonify({
            'success': True,
            'data': metrics
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@runtime_bp.route('/runtime-engines/initialize-defaults', methods=['POST'])
@admin_required # Use the custom decorator, which includes JWT verification
def initialize_default_engines():
    """Initialize the default runtime engines"""
    try:
        default_engines = [
            {
                'name': 'langgraph',
                'display_name': 'LangGraph + Open Agent Platform',
                'description': 'Interactive, low-latency dialogues & tool orchestration with graph-based workflows',
                'endpoint_url': 'http://langgraph-runtime:8000',
                'capabilities': {
                    'interactive_chat': True,
                    'tool_orchestration': True,
                    'visual_workflow_design': True,
                    'real_time_websocket': True,
                    'state_management': True
                }
            },
            {
                'name': 'crewai',
                'display_name': 'CrewAI',
                'description': 'Role-playing problem-solving with lean Python architecture',
                'endpoint_url': 'http://crewai-runtime:8000',
                'capabilities': {
                    'role_based_agents': True,
                    'collaborative_problem_solving': True,
                    'python_native': True,
                    'high_performance': True,
                    'multi_agent_coordination': True
                }
            },
            {
                'name': 'mastra',
                'display_name': 'Mastra',
                'description': 'TypeScript-first workflows & JavaScript ecosystem integration',
                'endpoint_url': 'http://mastra-runtime:8000',
                'capabilities': {
                    'typescript_native': True,
                    'durable_state_machines': True,
                    'serverless_deployment': True,
                    'javascript_ecosystem': True,
                    'rag_toolkit': True
                }
            },
            {
                'name': 'julep',
                'display_name': 'Julep',
                'description': 'Long-running, batch processing with declarative YAML pipelines',
                'endpoint_url': 'http://julep-runtime:8000',
                'capabilities': {
                    'batch_processing': True,
                    'yaml_pipelines': True,
                    'serverless_execution': True,
                    'long_running_workflows': True,
                    'persistent_state': True
                }
            },
            {
                'name': 'mindsdb',
                'display_name': 'MindsDB',
                'description': 'Automated machine learning and predictive analytics',
                'endpoint_url': 'http://mindsdb:47334',
                'capabilities': {
                    'automated_ml': True,
                    'predictive_analytics': True,
                    'sql_interface': True,
                    'time_series_forecasting': True,
                    'anomaly_detection': True
                }
            }
        ]
        
        created_engines = []
        for engine_data in default_engines:
            # Check if engine already exists
            existing_engine = RuntimeEngine.query.filter_by(name=engine_data['name']).first()
            if not existing_engine:
                engine = RuntimeEngine(**engine_data)
                db.session.add(engine)
                created_engines.append(engine_data['name'])
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'Initialized {len(created_engines)} default runtime engines',
            'created_engines': created_engines
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

