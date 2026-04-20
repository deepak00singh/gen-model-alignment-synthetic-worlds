from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from src.api.extensions import db

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='user') # e.g., 'user', 'admin'
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class EvaluationHistory(db.Model):
    __tablename__ = 'evaluation_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    model_id = db.Column(db.String(100), nullable=False)
    environment = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    generalization_score = db.Column(db.Float, nullable=True)
    alignment_score = db.Column(db.Float, nullable=True)
    total_score = db.Column(db.Float, nullable=True)
    
    user = db.relationship('User', backref=db.backref('evaluations', lazy=True))
