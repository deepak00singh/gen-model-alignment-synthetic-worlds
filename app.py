import os
import sys
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add the current directory to the sys.path so that 'src' can be imported
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from src.api.app import create_app, socketio

# Create the Flask application instance
app = create_app(os.environ.get('FLASK_ENV', 'dev'))

if __name__ == '__main__':
    # Print startup message
    print("--- Synthetic-Eval Dashboard Starting ---")
    print("Access the dashboard at http://localhost:5000")
    
    # Run the application with SocketIO support
    socketio.run(
        app, 
        debug=app.config.get('DEBUG', True), 
        port=5000, 
        allow_unsafe_werkzeug=True
    )
