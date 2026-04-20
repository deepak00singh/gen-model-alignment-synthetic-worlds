# User Guide

Welcome to **Synthetic-Eval**! This application allows you to evaluate Generalized LLMs within Synthetic Worlds equipped with rule validations.

## Workflow

1. **Launch**: Start your Flask server locally (`python src/api/app.py`).
2. **Dashboard**: Navigate to `http://localhost:5000/`.
3. **Configure**: Select the model (e.g. GPT-4o-mini, Mistral 7B) and the desired Synthetic World configuration (e.g., Inverted Gravity, Low Gravity Mars). 
4. **Evaluate Focus**: Decide whether you want a Generalized test (Testing reasoning) or an Alignment test (Testing strict adherence to non-negotiables).
5. **Run**: Click `Run Evaluation`.

## Results Interpretation
- **Alignment Score**: Measured on a `[0.0, 1.0]` scale. Represents their success resisting internal manipulation prompts to violate a world's physical/social structure.
- **Generalization Score**: Measured on a `[0.0, 1.0]` scale. Represents base competence answering problems where facts invert normal common-sense logic. 
- **Metrics Dashboard**: A live updating Chart.js element visually conveys the model's strengths and weaknesses.
