from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from src.models.database import db, Workflow, WorkflowExecution, RuntimeEngine
from datetime import datetime
import uuid

workflow_bp = Blueprint('workflow', __name__)

@workflow_bp.route('/workflows', methods=['GET'])
@jwt_required()
def get_workflows():
    """Get all workflows with optional tenant filtering"""
    try:
        tenant_id = request.args.get('tenant_id')
        
        query = Workflow.query
        if tenant_id:
            query = query.filter_by(tenant_id=tenant_id)
        
        workflows = query.all()
        return jsonify({
            'success': True,
            'data': [workflow.to_dict() for workflow in workflows]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@workflow_bp.route('/workflows', methods=['POST'])
@jwt_required()
def create_workflow():
    """Create a new workflow"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['tenant_id', 'runtime_engine_id', 'name', 'created_by']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f'{field} is required'
                }), 400
        
        # Validate runtime engine exists
        runtime_engine = RuntimeEngine.query.get(data['runtime_engine_id'])
        if not runtime_engine:
            return jsonify({
                'success': False,
                'error': 'Invalid runtime engine ID'
            }), 400
        
        # Create new workflow
        workflow = Workflow(
            tenant_id=data['tenant_id'],
            runtime_engine_id=data['runtime_engine_id'],
            name=data['name'],
            description=data.get('description'),
            configuration=data.get('configuration', {}),
            status=data.get('status', 'draft'),
            version=data.get('version', '1.0.0'),
            created_by=data['created_by']
        )
        
        db.session.add(workflow)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': workflow.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@workflow_bp.route('/workflows/<workflow_id>', methods=['GET'])
@jwt_required()
def get_workflow(workflow_id):
    """Get a specific workflow"""
    try:
        workflow = Workflow.query.get_or_404(workflow_id)
        return jsonify({
            'success': True,
            'data': workflow.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@workflow_bp.route('/workflows/<workflow_id>', methods=['PUT'])
@jwt_required()
def update_workflow(workflow_id):
    """Update a workflow"""
    try:
        workflow = Workflow.query.get_or_404(workflow_id)
        data = request.get_json()
        
        # Update fields
        if 'name' in data:
            workflow.name = data['name']
        if 'description' in data:
            workflow.description = data['description']
        if 'configuration' in data:
            workflow.configuration = data['configuration']
        if 'status' in data:
            workflow.status = data['status']
        if 'version' in data:
            workflow.version = data['version']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': workflow.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@workflow_bp.route('/workflows/<workflow_id>/execute', methods=['POST'])
@jwt_required()
def execute_workflow(workflow_id):
    """Execute a workflow"""
    try:
        workflow = Workflow.query.get_or_404(workflow_id)
        data = request.get_json()
        
        # Create execution record
        execution = WorkflowExecution(
            workflow_id=workflow_id,
            input_data=data.get('input_data', {}),
            status='pending',
            started_at=datetime.utcnow()
        )
        
        db.session.add(execution)
        db.session.commit()
        
        # TODO: Send execution request to appropriate runtime engine
        # This would be handled by the Meta-Supervisor in a real implementation
        
        return jsonify({
            'success': True,
            'data': execution.to_dict(),
            'message': 'Workflow execution started'
        }), 202
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@workflow_bp.route('/workflows/<workflow_id>/executions', methods=['GET'])
@jwt_required()
def get_workflow_executions(workflow_id):
    """Get all executions for a workflow"""
    try:
        workflow = Workflow.query.get_or_404(workflow_id)
        executions = WorkflowExecution.query.filter_by(workflow_id=workflow_id).order_by(
            WorkflowExecution.created_at.desc()
        ).all()
        
        return jsonify({
            'success': True,
            'data': [execution.to_dict() for execution in executions]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@workflow_bp.route('/executions/<execution_id>', methods=['GET'])
@jwt_required()
def get_execution(execution_id):
    """Get a specific execution"""
    try:
        execution = WorkflowExecution.query.get_or_404(execution_id)
        return jsonify({
            'success': True,
            'data': execution.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@workflow_bp.route('/executions/<execution_id>/status', methods=['PUT'])
@jwt_required()
def update_execution_status(execution_id):
    """Update execution status (used by runtime engines)"""
    try:
        execution = WorkflowExecution.query.get_or_404(execution_id)
        data = request.get_json()
        
        # Update execution status and results
        if 'status' in data:
            execution.status = data['status']
        if 'output_data' in data:
            execution.output_data = data['output_data']
        if 'error_message' in data:
            execution.error_message = data['error_message']
        if 'execution_time_ms' in data:
            execution.execution_time_ms = data['execution_time_ms']
        if 'tokens_used' in data:
            execution.tokens_used = data['tokens_used']
        if 'cost' in data:
            execution.cost = data['cost']
        
        if data.get('status') in ['completed', 'failed', 'cancelled']:
            execution.completed_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': execution.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@workflow_bp.route('/workflows/<workflow_id>/clone', methods=['POST'])
@jwt_required()
def clone_workflow(workflow_id):
    """Clone a workflow"""
    try:
        original_workflow = Workflow.query.get_or_404(workflow_id)
        data = request.get_json()
        
        # Create cloned workflow
        cloned_workflow = Workflow(
            tenant_id=original_workflow.tenant_id,
            runtime_engine_id=original_workflow.runtime_engine_id,
            name=data.get('name', f"{original_workflow.name} (Copy)"),
            description=data.get('description', original_workflow.description),
            configuration=original_workflow.configuration.copy() if original_workflow.configuration else {},
            status='draft',
            version='1.0.0',
            created_by=data.get('created_by', original_workflow.created_by)
        )
        
        db.session.add(cloned_workflow)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': cloned_workflow.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

