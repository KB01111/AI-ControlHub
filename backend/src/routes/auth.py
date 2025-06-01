from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from src.models.database import db, User, Tenant
from werkzeug.security import generate_password_hash, check_password_hash

auth_bp = Blueprint('auth', __name__)

# Registration Route
@auth_bp.route('/auth/register', methods=['POST'])
def register():
    data = request.json
    email = data.get('email')
    password = data.get('password')
    username = data.get('username')
    tenant_id = data.get('tenant_id')

    if not all([email, password, username, tenant_id]):
        return jsonify({'message': 'Missing required fields'}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({'message': 'User with this email already exists'}), 409

    tenant = Tenant.query.get(tenant_id)
    if not tenant:
        return jsonify({'message': 'Tenant not found'}), 404

    new_user = User(
        email=email,
        username=username,
        tenant_id=tenant_id
    )
    new_user.set_password(password)  # Use the method from the User model

    db.session.add(new_user)
    db.session.commit()

    # Exclude password hash from the response
    user_data = new_user.to_dict()
    user_data.pop('password_hash', None)

    return jsonify({'message': 'User registered successfully', 'user': user_data}), 201

# Login Route
@auth_bp.route('/auth/login', methods=['POST'])
def login():
    data = request.json
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'message': 'Email and password are required'}), 400

    user = User.query.filter_by(email=email).first()

    if not user or not user.check_password(password):  # Use the method from the User model
        return jsonify({'message': 'Invalid email or password'}), 401

    access_token = create_access_token(identity=user.id)
    return jsonify({'message': 'Login successful', 'access_token': access_token}), 200
