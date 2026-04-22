from functools import wraps
from flask_jwt_extended import get_jwt, get_jwt_identity, verify_jwt_in_request
from flask import jsonify, request, g
import logging
from pydantic import BaseModel, ValidationError

def admin_required():
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            verify_jwt_in_request()
            # Role may be stored either in identity (legacy) or as JWT claims (current).
            identity = get_jwt_identity()
            jwt_claims = get_jwt()
            role = None
            if isinstance(identity, dict):
                role = identity.get("role")
            if role is None:
                role = jwt_claims.get("role")
            if role != 'admin':
                return jsonify(msg="Admins only!"), 403
            return fn(*args, **kwargs)
        return decorator
    return wrapper

def apply_security_headers(response):
    """
    Middleware to add security headers to every response.
    """
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline'; img-src 'self' data:;"
    return response

def validate_schema(schema: BaseModel):
    def wrapper(fn):
        @wraps(fn)
        def decorator(*args, **kwargs):
            try:
                if request.is_json:
                    # Sanitize slightly or just rely on pydantic
                    validated = schema(**request.json)
                    g.validated_data = validated
                else:
                    return jsonify({"success": False, "error": "Request must be JSON"}), 400
            except ValidationError as e:
                return jsonify({"success": False, "error": str(e)}), 400
            return fn(*args, **kwargs)
        return decorator
    return wrapper
