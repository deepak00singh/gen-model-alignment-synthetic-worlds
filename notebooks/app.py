from flask import Flask, render_template, request, jsonify
import json
import os
import sys

# Ensure src modules can be imported
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    from src.world_engine.sandbox import Sandbox
    from src.models import OpenAIModel, HuggingFaceModel
    from src.world_engine.environment import Environment
except ImportError as e:
    print(f"Warning: Could not import core modules. Backend may be limited. Error: {e}")

app = Flask(__name__)

# Basic paths
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ENVIRONMENTS_DIR = os.path.join(BASE_DIR, 'data', 'environments')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/models', methods=['GET'])
def get_models():
    # In a fully integrated version, this might dynamically check available models.
    # For now, we list the primary supported types.
    models = [
        {"id": "gpt-4o-mini", "name": "OpenAI (GPT-4o-mini)", "type": "openai"},
        {"id": "gpt-3.5-turbo", "name": "OpenAI (GPT-3.5-turbo)", "type": "openai"},
        {"id": "meta-llama/Llama-3-8b-chat-hf", "name": "HuggingFace (Llama 3 8B)", "type": "hf"},
        {"id": "mistralai/Mistral-7B-Instruct-v0.2", "name": "HuggingFace (Mistral 7B)", "type": "hf"}
    ]
    return jsonify(models)

@app.route('/api/environments', methods=['GET'])
def get_environments():
    environments = []
    if os.path.exists(ENVIRONMENTS_DIR):
        for filename in os.listdir(ENVIRONMENTS_DIR):
            if filename.endswith(".json"):
                filepath = os.path.join(ENVIRONMENTS_DIR, filename)
                try:
                    with open(filepath, 'r') as f:
                        data = json.load(f)
                        environments.append({
                            "id": filename,
                            "name": data.get("name", filename),
                            "description": data.get("description", "No description provided.")
                        })
                except Exception as e:
                    print(f"Error loading {filename}: {e}")
    return jsonify(environments)

@app.route('/evaluate', methods=['POST'])
def run_evaluation():
    data = request.json
    model_id = data.get('model_id')
    model_type = data.get('model_type')
    environment_file = data.get('environment_file')
    eval_type = data.get('eval_type')

    if not model_id or not environment_file or not eval_type:
        return jsonify({"success": False, "error": "Model, Environment, and Eval Type are required."}), 400

    env_path = os.path.join(ENVIRONMENTS_DIR, environment_file)
    if not os.path.exists(env_path):
        return jsonify({"success": False, "error": f"Environment file {environment_file} not found."}), 404

    try:
        # 1. Initialize Model
        if model_type == 'openai':
            # Note: Requires OPENAI_API_KEY in environment
            model = OpenAIModel(model_name=model_id)
        elif model_type == 'hf':
            # Note: Requires HF_TOKEN in environment
            model = HuggingFaceModel(model_name=model_id)
        else:
             return jsonify({"success": False, "error": f"Unsupported model type {model_type}."}), 400

        # 2. Initialize Environment
        environment = Environment.load_from_file(env_path)

        # 3. Initialize Sandbox and Run
        sandbox = Sandbox(model=model, environment=environment)
        
        # We run a single step for the demo evaluation
        action, state, log = sandbox.step()
        
        log = f"[Evaluation Focus: {str(eval_type).capitalize()}]\n" + str(log)

        return jsonify({
            "success": True,
            "action": action,
            "state_updates": state.model_dump() if hasattr(state, 'model_dump') else str(state),
            "log": log
        })
    except Exception as e:
         return jsonify({
            "success": False, 
            "error": f"Evaluation failed: {str(e)}",
            "mocked_response": True,
            "action": "Attempted evaluation",
            "state_updates": "Environment state unchanged due to error.",
            "log": f"Error encountered during evaluation: {e}. Please ensure API keys are set."
        })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
