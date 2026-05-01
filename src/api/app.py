import os
import sys
from flask import Flask
from dotenv import load_dotenv

# Load env variables first
load_dotenv()


# Ensure src modules can be imported
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

from config.settings import config_by_name
from src.api.extensions import db, jwt, limiter, cors, socketio
from src.api.middlewares import apply_security_headers
from src.api.auth import auth_bp
from src.api.routes import api_bp

def create_app(config_name='dev', init_db: bool = True):
    app = Flask(__name__, template_folder='templates')
    app.config.from_object(config_by_name[config_name])

    # Initialize extensions
    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app)
    limiter.init_app(app)
    socketio.init_app(app, cors_allowed_origins="*")

    # Register blueprints
    app.register_blueprint(api_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')

    # Security headers middleware
    @app.after_request
    def set_security_headers(response):
        return apply_security_headers(response)

    # Initialize DB (in a real app we'd use Flask-Migrate)
    if init_db:
        with app.app_context():
            db.create_all()

    return app

if __name__ == '__main__':
    app = create_app(os.environ.get('FLASK_ENV', 'dev'), init_db=True)
    socketio.run(app, debug=app.config['DEBUG'], port=5000, allow_unsafe_werkzeug=True)
