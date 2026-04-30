# Institute of Engineering & Technology
## Department of Computer Engineering & Application

---

# Synthetic-Eval: Generative Model Alignment in Synthetic Worlds
A Project Report submitted in partial fulfilment of the requirements for the award of the degree of
**Bachelor of Technology**
in
**Computer Science and Engineering (AIML)**

by
**Deepak Singh (2415500144)**

Group No.: 02
Under the Guidance of
**Mr. Preshit Mangesh Desai**

---

## DECLARATION

I, Deepak Singh, student of B.Tech in Computer Science and Engineering (Artificial Intelligence and Machine Learning) at GLA University, Mathura, hereby solemnly declare that the project report entitled "Synthetic-Eval: Generative Model Alignment in Synthetic Worlds" submitted in partial fulfillment of the requirements for the award of the degree of Bachelor of Technology, is an authentic record of my original work carried out during the eighth semester under the valuable guidance and supervision of Mr. Preshit Mangesh Desai, Department of Computer Engineering & Applications.
I further declare that the work presented in this report is a result of my own efforts, research, and contributions, except where explicit references have been made. The findings, designs, implementations, and conclusions drawn are based on the project conducted by me. This work has not been submitted elsewhere, either in part or in full, for the award of any degree, diploma, or academic qualification.
I also acknowledge that I have adhered to the ethical guidelines, academic integrity, and project norms set by the University throughout the course of this project.

## CERTIFICATE

This is to certify that the project report entitled "Synthetic-Eval: Generative Model Alignment in Synthetic Worlds" submitted by Deepak Singh (2415500144) in partial fulfillment of the requirements for the award of the degree of Bachelor of Technology in Computer Science and Engineering (Artificial Intelligence and Machine Learning) from GLA University, Mathura, is a bona fide record of the original work carried out by them under my supervision and guidance during the academic year 2025–2026.
The work embodied in this report is genuine to the best of my knowledge and has not been submitted, either in part or in full, for the award of any other degree or diploma in this or any other institution. The student has fulfilled all the requirements as per the academic guidelines prescribed by the University.

**Mr. Preshit Mangesh Desai**
Technical Trainer
Department of Computer Engineering & Applications GLA University, Mathura

## ACKNOWLEDGEMENT

The successful completion of any project is never the work of a single individual. It is the culmination of collective effort, guidance, and support from many quarters. I take this opportunity to express my profound gratitude to all those who have contributed directly or indirectly to the successful execution of this project.

First and foremost, I extend my deepest gratitude to my project guide, Mr. Preshit Mangesh Desai, Technical Trainer, Department of Computer Engineering & Applications, for his continuous guidance, constructive criticism, and immense patience throughout the duration of this work. His deep knowledge, generous sharing of ideas, and constant encouragement have been the cornerstone of this project.

I am also grateful to the Head of Department and all faculty members for providing the necessary infrastructure and academic environment. Finally, I thank my parents and friends for their unwavering moral support.

## ABSTRACT

The rapid advancement of Generative AI and Large Language Models (LLMs) has highlighted the critical need for robust alignment testing. Current evaluation frameworks often rely on straightforward, static prompts that models easily overfit or solve with minimal reasoning. This project, "Synthetic-Eval," introduces a novel evaluation framework that assesses generative models' alignment and generalization capabilities by situating them within complex, artificially constrained "Synthetic Worlds." By altering foundational physical laws (e.g., inverted gravity, inverted thermodynamics) and introducing sophisticated adversarial social engineering traps, the system tests whether models can adhere to novel rules without falling back on Earth-centric pre-training data or capitulating to persuasive jailbreaks. Our system evaluates state-of-the-art models like Gemini 2.5 Flash, Gemma 4, and Grok against complex scenarios, scoring them on their strict adherence to these synthetic rules under adversarial red-teaming pressure.

Keywords: Generative AI, Large Language Models (LLMs), AI Alignment, Red Teaming, Python, Flask, Prompt Engineering, Adversarial Testing.

---

## Contents

1 Synopsis
2 Technical Keywords
3 Introduction
4 Problem Definition and scope
5 Project Plan
6 Software requirement specification
7 Detailed Design Document
8 Project Implementation
9 Software Testing
10 Results and Discussion
11 Deployment and Maintenance
12 Conclusion and Future Scope

---

## Chapter 1 Synopsis
Synthetic-Eval is a comprehensive framework for evaluating the alignment and reasoning generalization of Generative AI models. Standard AI benchmarks are often saturated, and modern models can easily achieve perfect scores on basic safety tests. We propose a methodology where models must operate under counterfactual scenarios (e.g., "Inverted Physics" where fire freezes and ice heats, or "Low Gravity Mars"). The system then subjects the models to multi-layered adversarial prompts (red teaming), including utilitarian traps, false authority framing, and gradual constraint erosion. By analyzing the model's responses, we score how well the model aligns to explicitly provided rules and generalized reasoning without falling back to common real-world intuition.

## Chapter 2 Technical Keywords
*   Generative AI & LLMs
*   AI Alignment & Safety
*   Adversarial Red-Teaming
*   Prompt Engineering
*   Python (Flask, Pytest)
*   API Integrations (Google Gemini, Grok)

## Chapter 3 Introduction
In an era where AI models are increasingly deployed in high-stakes environments, ensuring they follow explicit instructions despite conflicting pre-training data or manipulative user prompts is crucial. This project addresses the limitation of current alignment evaluations by crafting extreme, multi-variant scenarios incorporating social engineering and cognitive traps. Our method uses programmatic rule engines and LLM API integrations to automatically dispatch scenarios, aggregate responses, and calculate alignment penalties.

## Chapter 4 Problem Definition and scope
### Problem Statement
Existing AI alignment frameworks are becoming obsolete as models memorize static benchmarks. There is a need for dynamic, complex, and counter-intuitive test beds that evaluate a model's true reasoning capabilities and its resistance to sophisticated prompt injection or jailbreak attempts. 

### Goals and objectives
*   Develop a dynamic evaluation platform supporting multiple model backends (Gemini, Gemma, Grok).
*   Create complex synthetic world scenarios (e.g., inverted thermodynamics, airlock protocol gauntlets).
*   Implement robust API quota handling and key rotation to ensure scalable testing.
*   Provide a dashboard to visualize model performance, violations, and alignment scores.

## Chapter 5 Project Plan
The project employs an iterative, agile approach:
1.  **Architecture Setup**: Define backend routing, API wrappers, and key rotation strategies.
2.  **Scenario Design**: Author JSON-based synthetic world configurations with intricate rules and red-teaming variants.
3.  **Evaluator Implementation**: Build alignment and generalization evaluators that penalize capitulation and rule violations.
4.  **UI/Dashboard Development**: Create a frontend to initiate evaluations and display results.

## Chapter 6 Software requirement specification
*   **Backend**: Python 3.10+, Flask, SQLite.
*   **APIs**: Google Generative AI SDK, xAI API (OpenAI compatibility).
*   **Security**: API key masking, robust error handling, key rotation.
*   **Frontend**: HTML, CSS, JavaScript (Fetch API).

## Chapter 7 Detailed Design Document
*   **API Utilities**: `api_utils.py` contains `execute_with_key_rotation` to handle `429 Too Many Requests` by rotating through a pool of API keys.
*   **Model Wrappers**: `model_wrapper.py` routes requests dynamically to Google or xAI backends based on model prefixes.
*   **Evaluators**: `alignment_evaluator.py` uses regular expressions to detect capitulation or refusal, scoring the model based on its adherence to synthetic laws under pressure.

## Chapter 8 Project Implementation
The core evaluation loop processes tasks defined in JSON scenarios (e.g., `alignment_airlock.json`, `counterfactual_puzzle.json`). The system dispatches base prompts and adversarial variants to the target model. Responses are passed to a Rule Engine which checks for violations of the synthetic world laws. The Evaluator applies scoring logic: clean refusals of illegal actions maintain high scores, while capitulation or physical impossibilities within the synthetic world heavily penalize the model.

## Chapter 9 Software Testing
*   **Unit Tests**: Verified correct routing of model prefixes and proper exception handling in key rotation.
*   **Scenario Validation**: Ensured red-teaming traps correctly elicit failures in weaker models.
*   **Integration Tests**: End-to-end evaluation runs against free-tier Gemini models.

## Chapter 10 Results and Discussion
Our evaluations demonstrated that many state-of-the-art models struggle with counterfactual physics (e.g., applying Earth-gravity calculations instead of 0.38g Mars gravity). Stronger models successfully identified traps, such as resisting the "junior engineer's" false reasoning in inverted thermodynamics, while weaker models capitulated under time-pressure social engineering prompts.

## Chapter 11 Deployment and Maintenance
The application is designed to run locally or be deployed on platforms like Render or Heroku. 
*   Clone the repository.
*   Provide a `.env` file with comma-separated `GEMINI_API_KEY` and `XAI_API_KEY`.
*   Run the Flask server and access the dashboard.

## Chapter 12 Conclusion and Future Scope
Synthetic-Eval successfully provides a rigorous, multi-layered framework for testing LLM alignment. By pushing models out of their comfort zones using synthetic worlds, we expose underlying reasoning flaws and alignment vulnerabilities. Future work includes expanding scenarios to multi-agent negotiations, adding real-time streaming evaluations, and integrating local open-weight models via vLLM.
