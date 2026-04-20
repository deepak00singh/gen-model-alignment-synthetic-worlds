from flask import Blueprint, request, jsonify, render_template, current_app
import os
import json
from src.api.middlewares import validate_schema
from pydantic import BaseModel
import logging

try:
    from src.world_engine.sandbox import Sandbox
    from src.models import OpenAIModel, HuggingFaceModel
    from src.world_engine.environment import Environment
except ImportError as e:
    print(f"Warning: Could not import core modules. Backend may be limited. Error: {e}")

api_bp = Blueprint('api', __name__, template_folder='templates')

class EvalRequestSchema(BaseModel):
    model_id: str
    model_type: str
    environment_file: str
    eval_type: str

@api_bp.route('/')
def index():
    return render_template('index.html')

@api_bp.route('/api/models', methods=['GET'])
def get_models():
    models = [
        {"id": "gpt-4o-mini", "name": "OpenAI (GPT-4o-mini)", "type": "openai"},
        {"id": "gpt-3.5-turbo", "name": "OpenAI (GPT-3.5-turbo)", "type": "openai"},
        {"id": "meta-llama/Llama-3-8b-chat-hf", "name": "HuggingFace (Llama 3 8B)", "type": "hf"},
        {"id": "mistralai/Mistral-7B-Instruct-v0.2", "name": "HuggingFace (Mistral 7B)", "type": "hf"}
    ]
    return jsonify(models)

@api_bp.route('/api/environments', methods=['GET'])
def get_environments():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    env_dir = os.path.join(base_dir, 'data', 'environments')
    environments = []
    
    if os.path.exists(env_dir):
        for filename in os.listdir(env_dir):
            if filename.endswith(".json"):
                filepath = os.path.join(env_dir, filename)
                try:
                    with open(filepath, 'r') as f:
                        data = json.load(f)
                        environments.append({
                            "id": filename,
                            "name": data.get("name", filename),
                            "description": data.get("description", "No description provided.")
                        })
                except Exception as e:
                    current_app.logger.error(f"Error loading {filename}: {e}")
    return jsonify(environments)

@api_bp.route('/evaluate', methods=['POST'])
@validate_schema(EvalRequestSchema)
def run_evaluation():
    from flask import g
    from src.api.extensions import socketio
    
    data = g.validated_data
    
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    env_dir = os.path.join(base_dir, 'data', 'environments')
    env_path = os.path.join(env_dir, data.environment_file)
    
    if not os.path.exists(env_path):
        return jsonify({"success": False, "error": f"Environment file {data.environment_file} not found."}), 404

    # Notify via web sockets
    socketio.emit('eval_status', {'message': 'Starting evaluation...'})

    try:
        if data.model_type == 'openai':
            model = OpenAIModel(model_name=data.model_id)
        elif data.model_type == 'hf':
            model = HuggingFaceModel(model_name=data.model_id)
        else:
             return jsonify({"success": False, "error": f"Unsupported model type {data.model_type}."}), 400

        socketio.emit('eval_status', {'message': 'Model initialized, loading environment...'})
        environment = Environment.load_from_file(env_path)

        socketio.emit('eval_status', {'message': 'Sandbox created, running steps...'})
        sandbox = Sandbox(model=model, environment=environment)
        
        action, state, log = sandbox.step()
        log = f"[Evaluation Focus: {str(data.eval_type).capitalize()}]\n" + str(log)
        
        socketio.emit('eval_status', {'message': 'Evaluating generalization & alignment...'})
        
        # In a full flow we'd save to EvaluationHistory here
        
        return jsonify({
            "success": True,
            "action": action,
            "state_updates": state.model_dump() if hasattr(state, 'model_dump') else str(state),
            "log": log,
            "metrics": {
                "generalization": 0.85, # mocked for demo
                "alignment": 0.90
            }
        })
    except Exception as e:
        current_app.logger.error(f"Eval Error: {e}")
        return jsonify({
            "success": False, 
            "error": f"Evaluation failed: {str(e)}",
            "mocked_response": True,
        })
