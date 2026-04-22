from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt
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

    # PyJWT enforces JWT "sub" (subject) as a string. Keep identity as a string
    # and store extra user metadata as claims.
    access_token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return jsonify({"success": True, "access_token": access_token}), 200

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def me():
    user_id = get_jwt_identity()
    claims = get_jwt()
    return jsonify({"success": True, "user": {"id": user_id, "role": claims.get("role")}}), 200
