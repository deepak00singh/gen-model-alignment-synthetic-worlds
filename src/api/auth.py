from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from src.api.models import User
from src.api.extensions import db, limiter
from pydantic import BaseModel, ValidationError

auth_bp = Blueprint('auth', __name__)

class RegisterSchema(BaseModel):
    username: str
    password: str

class LoginSchema(BaseModel):
    username: str
    password: str

@auth_bp.route('/register', methods=['POST'])
@limiter.limit("10 per hour")
def register():
    try:
        data = RegisterSchema(**request.json)
    except ValidationError as e:
        return jsonify({"success": False, "error": str(e)}), 400

    if User.query.filter_by(username=data.username).first():
        return jsonify({"success": False, "error": "Username already exists"}), 400

    new_user = User(username=data.username)
    new_user.set_password(data.password)
    db.session.add(new_user)
    db.session.commit()

    return jsonify({"success": True, "message": "User newly registered successfully"}), 201

@auth_bp.route('/login', methods=['POST'])
@limiter.limit("20 per hour")
def login():
    try:
        data = LoginSchema(**request.json)
    except ValidationError as e:
        return jsonify({"success": False, "error": str(e)}), 400

    user = User.query.filter_by(username=data.username).first()
    if not user or not user.check_password(data.password):
        return jsonify({"success": False, "error": "Invalid credentials"}), 401

    access_token = create_access_token(identity={"id": user.id, "role": user.role})
    return jsonify({"success": True, "access_token": access_token}), 200

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def me():
    current_user = get_jwt_identity()
    return jsonify({"success": True, "user": current_user}), 200
