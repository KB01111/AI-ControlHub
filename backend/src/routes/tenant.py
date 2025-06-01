from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from src.models.database import db, Tenant, User
from werkzeug.security import generate_password_hash
import uuid

tenant_bp = Blueprint('tenant', __name__)

@tenant_bp.route('/tenants', methods=['GET'])
@jwt_required()
def get_tenants():
    """Get all tenants"""
    try:
        tenants = Tenant.query.all()
        return jsonify({
            'success': True,
            'data': [tenant.to_dict() for tenant in tenants]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@tenant_bp.route('/tenants', methods=['POST'])
@jwt_required()
def create_tenant():
    """Create a new tenant"""
    try:
        data = request.get_json()
        
        # Validate required fields
        if not data.get('name') or not data.get('slug'):
            return jsonify({
                'success': False,
                'error': 'Name and slug are required'
            }), 400
        
        # Check if slug already exists
        existing_tenant = Tenant.query.filter_by(slug=data['slug']).first()
        if existing_tenant:
            return jsonify({
                'success': False,
                'error': 'Tenant with this slug already exists'
            }), 400
        
        # Create new tenant
        tenant = Tenant(
            name=data['name'],
            slug=data['slug'],
            description=data.get('description'),
            settings=data.get('settings', {})
        )
        
        db.session.add(tenant)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': tenant.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@tenant_bp.route('/tenants/<tenant_id>', methods=['GET'])
@jwt_required()
def get_tenant(tenant_id):
    """Get a specific tenant"""
    try:
        tenant = Tenant.query.get_or_404(tenant_id)
        return jsonify({
            'success': True,
            'data': tenant.to_dict()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@tenant_bp.route('/tenants/<tenant_id>', methods=['PUT'])
@jwt_required()
def update_tenant(tenant_id):
    """Update a tenant"""
    try:
        tenant = Tenant.query.get_or_404(tenant_id)
        data = request.get_json()
        
        # Update fields
        if 'name' in data:
            tenant.name = data['name']
        if 'description' in data:
            tenant.description = data['description']
        if 'settings' in data:
            tenant.settings = data['settings']
        if 'is_active' in data:
            tenant.is_active = data['is_active']
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': tenant.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@tenant_bp.route('/tenants/<tenant_id>', methods=['DELETE'])
@jwt_required()
def delete_tenant(tenant_id):
    """Delete a tenant"""
    try:
        tenant = Tenant.query.get_or_404(tenant_id)
        
        # Check if tenant has users
        user_count = User.query.filter_by(tenant_id=tenant_id).count()
        if user_count > 0:
            return jsonify({
                'success': False,
                'error': 'Cannot delete tenant with existing users'
            }), 400
        
        db.session.delete(tenant)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Tenant deleted successfully'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@tenant_bp.route('/tenants/<tenant_id>/users', methods=['GET'])
@jwt_required()
def get_tenant_users(tenant_id):
    """Get all users for a tenant"""
    try:
        tenant = Tenant.query.get_or_404(tenant_id)
        users = User.query.filter_by(tenant_id=tenant_id).all()
        
        return jsonify({
            'success': True,
            'data': [user.to_dict() for user in users]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@tenant_bp.route('/tenants/<tenant_id>/users', methods=['POST'])
@jwt_required()
def create_tenant_user(tenant_id):
    """Create a new user for a tenant"""
    try:
        tenant = Tenant.query.get_or_404(tenant_id)
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['email', 'username', 'password']
        for field in required_fields:
            if not data.get(field):
                return jsonify({
                    'success': False,
                    'error': f'{field} is required'
                }), 400
        
        # Check if email already exists
        existing_user = User.query.filter_by(email=data['email']).first()
        if existing_user:
            return jsonify({
                'success': False,
                'error': 'User with this email already exists'
            }), 400
        
        # Create new user
        user = User(
            tenant_id=tenant_id,
            email=data['email'],
            username=data['username'],
            password_hash=generate_password_hash(data['password']),
            role=data.get('role', 'user')
        )
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'data': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

