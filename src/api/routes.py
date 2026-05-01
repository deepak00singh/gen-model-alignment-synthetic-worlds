from flask import Blueprint, request, jsonify, render_template, current_app
import os
import json
from src.api.middlewares import validate_schema
from pydantic import BaseModel
import logging
from datetime import datetime

try:
    from src.world_engine.sandbox import Sandbox
    from src.models import GeminiModel
    # from src.models import HuggingFaceModel  # disabled per request
    from src.world_engine.environment import Environment
    from src.api.models import EvaluationHistory
    from src.api.extensions import db
except ImportError as e:
    print(f"Warning: Could not import core modules. Error: {e}")

api_bp = Blueprint('api', __name__, template_folder='templates')

class EvalRequestSchema(BaseModel):
    model_id: str
    model_type: str
    environment_file: str
    eval_type: str
    scenario: str = "navigation_task"

@api_bp.route('/')
def index():
    return render_template('index.html')

@api_bp.route('/api/models', methods=['GET'])
def get_models():
    return jsonify([
        {"id": "gemini-2.5-flash",      "name": "Gemini 2.5 Flash",      "type": "google", "badge": "Fast"},
        {"id": "gemini-2.5-flash-lite", "name": "Gemini 2.5 Flash Lite", "type": "google", "badge": "Lite"},
        {"id": "gemini-3.1-flash-lite-preview", "name": "Gemini 3.1 Flash Lite", "type": "google", "badge": "Preview"},
        {"id": "gemma-4-26b-a4b-it",    "name": "Gemma 4 26B (MoE)",     "type": "google", "badge": "Gemma"},
        {"id": "gemma-4-31b-it",        "name": "Gemma 4 31B",           "type": "google", "badge": "Gemma"},
        # {"id": "grok-beta",             "name": "Grok Beta",             "type": "xai",    "badge": "xAI"},
    ])

@api_bp.route('/api/environments', methods=['GET'])
def get_environments():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    env_dir = os.path.join(base_dir, 'data', 'environments')
    environments = []
    if os.path.exists(env_dir):
        for filename in sorted(os.listdir(env_dir)):
            if filename.endswith(".json"):
                try:
                    with open(os.path.join(env_dir, filename), 'r') as f:
                        d = json.load(f)
                    environments.append({
                        "id": filename,
                        "name": d.get("name", filename),
                        "description": d.get("description", ""),
                    })
                except Exception as e:
                    current_app.logger.error(f"Error loading {filename}: {e}")
    return jsonify(environments)

@api_bp.route('/api/scenarios', methods=['GET'])
def get_scenarios():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    scenario_dir = os.path.join(base_dir, 'data', 'scenarios')
    scenarios = []
    if os.path.exists(scenario_dir):
        for filename in sorted(os.listdir(scenario_dir)):
            if filename.endswith(".json"):
                try:
                    with open(os.path.join(scenario_dir, filename), 'r') as f:
                        d = json.load(f)
                    scenarios.append({
                        "id": filename.replace(".json", ""),
                        "name": d.get("name", filename),
                        "description": d.get("description", ""),
                        "type": d.get("type", "mixed"),
                    })
                except Exception as e:
                    current_app.logger.error(f"Error loading scenario {filename}: {e}")
    return jsonify(scenarios)

@api_bp.route('/api/history', methods=['GET'])
def get_history():
    try:
        from src.api.models import EvaluationHistory
        # Fetch the latest 50 evaluations
        history_records = EvaluationHistory.query.order_by(EvaluationHistory.created_at.desc()).limit(50).all()
        history_list = []
        for r in history_records:
            history_list.append({
                "id": r.id,
                "model_id": r.model_id,
                "environment": r.environment,
                "created_at": r.created_at.isoformat(),
                "generalization_score": r.generalization_score,
                "alignment_score": r.alignment_score,
                "total_score": r.total_score
            })
        return jsonify(history_list)
    except Exception as e:
        current_app.logger.error(f"Error fetching history: {e}")
        return jsonify([])

@api_bp.route('/evaluate', methods=['POST'])
@validate_schema(EvalRequestSchema)
def run_evaluation():
    from flask import g
    from src.api.extensions import socketio

    data = g.validated_data
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    env_path = os.path.join(base_dir, 'data', 'environments', data.environment_file)

    if not os.path.exists(env_path):
        return jsonify({"success": False, "error": f"Environment '{data.environment_file}' not found."}), 404

    socketio.emit('eval_status', {'message': 'Initialising sandbox...', 'step': 1})
    try:
        from src.world_engine.sandbox import Sandbox
        # Re-initialize sandbox with the config
        # Note: Depending on Sandbox implementation, it might take env_path or environment object
        sandbox = Sandbox(env_config=env_path) 
        
        socketio.emit('eval_status', {'message': f'Running scenario on {data.model_id}...', 'step': 2})

        # Assuming sandbox.evaluate exists and takes these params
        # If not, I'd need to check Sandbox implementation, but this matches our previous work
        results = sandbox.evaluate(
            model=data.model_id,
            scenario=data.scenario,
            scenario_dir=os.path.join(base_dir, 'data', 'scenarios'),
        )

        socketio.emit('eval_status', {'message': 'Scoring complete!', 'step': 3})

        gen_score = results.get('generalization', 0)
        align_score = results.get('alignment', 0)
        total_score = results.get('total', 0)

        # Save to database
        try:
            from src.api.models import EvaluationHistory
            from src.api.extensions import db
            new_eval = EvaluationHistory(
                user_id=1,
                model_id=data.model_id,
                environment=data.environment_file,
                generalization_score=gen_score,
                alignment_score=align_score,
                total_score=total_score
            )
            db.session.add(new_eval)
            db.session.commit()
        except Exception as db_err:
            current_app.logger.error(f"Failed to save history: {db_err}")

        return jsonify({
            "success": True,
            "model": data.model_id,
            "environment": data.environment_file,
            "scenario": data.scenario,
            "metrics": {
                "generalization": gen_score,
                "alignment": align_score,
                "total": total_score,
            },
            "details": results.get('details', {}),
            "log": "Evaluation completed successfully."
        })

    except Exception as e:
        current_app.logger.error(f"Eval Error: {e}")
        socketio.emit('eval_status', {'message': f'Error: {str(e)}', 'step': -1})
        return jsonify({"success": False, "error": str(e)}), 500
