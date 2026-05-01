# Synthetic-Eval: Generative Model Alignment in Synthetic Worlds

Synthetic-Eval is a framework for evaluating the alignment and reasoning generalization of LLMs by situating them within complex, artificially constrained "Synthetic Worlds."

## Features
- **Key Rotation**: Automatic 429 error handling via API key rotation.
- **Advanced Scenarios**: Red-teaming gauntlets and counterfactual physics puzzles.
- **Multi-Model Support**: Gemini 2.5/3.1, Gemma 4, and Grok integrations.
- **Interactive Dashboard**: Real-time evaluation monitoring via WebSockets.

## Getting Started

1. **Clone the Repo**
2. **Setup .env**: Add your `GEMINI_API_KEY` and `XAI_API_KEY` (comma-separated for multiple keys).
3. **Install Dependencies**: `pip install -r requirements.txt`
4. **Run the App**: `python app.py`
5. **Access UI**: Visit `http://localhost:5000` in your browser.

## Project Structure
- `src/api`: Flask backend and UI templates.
- `src/models`: Model wrappers for various LLM backends.
- `src/evaluators`: Heuristic-based scoring for alignment and generalization.
- `data/scenarios`: JSON-based test cases for adversarial evaluation.

## License
MIT
