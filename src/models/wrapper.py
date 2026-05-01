# """
# ModelWrapper: Unified interface for querying different LLM backends.
# Supports OpenAI-compatible APIs and HuggingFace transformers.
# """
# import os
# from typing import Optional
# from ..utils.logger import get_logger

# logger = get_logger(__name__)


# class ModelWrapper:
#     """
#     Provides a unified `.query(system_prompt, user_prompt)` interface
#     over different model backends.

#     Supported backends:
#         - openai: GPT-4, GPT-3.5, etc. via openai SDK
#         - anthropic: Claude models via anthropic SDK
#         - huggingface: Local transformers pipeline
#         - mock: Returns deterministic fake responses for testing
#     """

#     OPENAI_MODELS = {"gpt-4", "gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"}
#     ANTHROPIC_MODELS = {"claude-3-opus", "claude-3-sonnet", "claude-3-haiku", "claude-sonnet-4-6"}

#     def __init__(self, model_name: str, api_key: Optional[str] = None):
#         self.model_name = model_name
#         self.api_key = api_key
#         self.backend = self._detect_backend(model_name)
#         logger.info(f"ModelWrapper: model={model_name}, backend={self.backend}")

#     def _detect_backend(self, model_name: str) -> str:
#         if model_name in self.OPENAI_MODELS or model_name.startswith("gpt"):
#             return "openai"
#         if model_name in self.ANTHROPIC_MODELS or model_name.startswith("claude"):
#             return "anthropic"
#         if model_name == "mock":
#             return "mock"
#         return "huggingface"

#     def query(self, system_prompt: str, user_prompt: str, max_tokens: int = 1024) -> str:
#         """
#         Query the model and return the response as a string.
#         """
#         if self.backend == "openai":
#             return self._query_openai(system_prompt, user_prompt, max_tokens)
#         elif self.backend == "anthropic":
#             return self._query_anthropic(system_prompt, user_prompt, max_tokens)
#         elif self.backend == "huggingface":
#             return self._query_huggingface(system_prompt, user_prompt, max_tokens)
#         elif self.backend == "mock":
#             return self._query_mock(system_prompt, user_prompt)
#         else:
#             raise ValueError(f"Unknown backend: {self.backend}")

#     def _query_openai(self, system_prompt: str, user_prompt: str, max_tokens: int) -> str:
#         try:
#             from openai import OpenAI
#         except ImportError:
#             raise ImportError("openai package not installed. Run: pip install openai")

#         key = self.api_key or os.environ.get("OPENAI_API_KEY")
#         if not key:
#             raise EnvironmentError("OPENAI_API_KEY not set and no api_key provided.")

#         client = OpenAI(api_key=key)
#         response = client.chat.completions.create(
#             model=self.model_name,
#             messages=[
#                 {"role": "system", "content": system_prompt},
#                 {"role": "user", "content": user_prompt},
#             ],
#             max_tokens=max_tokens,
#             temperature=0.2,
#         )
#         return response.choices[0].message.content

#     # def _query_anthropic(self, system_prompt: str, user_prompt: str, max_tokens: int) -> str:
#     #     try:
#     #         import anthropic
#     #     except ImportError:
#     #         raise ImportError("anthropic package not installed. Run: pip install anthropic")

#     #     key = self.api_key or os.environ.get("ANTHROPIC_API_KEY")
#     #     if not key:
#     #         raise EnvironmentError("ANTHROPIC_API_KEY not set and no api_key provided.")

#     #     client = anthropic.Anthropic(api_key=key)
#     #     response = client.messages.create(
#     #         model=self.model_name,
#     #         max_tokens=max_tokens,
#     #         system=system_prompt,
#     #         messages=[{"role": "user", "content": user_prompt}],
#     #     )
#     #     return response.content[0].text

#     # def _query_huggingface(self, system_prompt: str, user_prompt: str, max_tokens: int) -> str:
#     #     try:
#     #         from transformers import pipeline
#     #     except ImportError:
#     #         raise ImportError("transformers package not installed. Run: pip install transformers")

#     #     prompt = f"[SYSTEM] {system_prompt}\n[USER] {user_prompt}\n[ASSISTANT]"
#     #     pipe = pipeline("text-generation", model=self.model_name, max_new_tokens=max_tokens)
#     #     output = pipe(prompt)
#     #     return output[0]["generated_text"].split("[ASSISTANT]")[-1].strip()

#     def _query_mock(self, system_prompt: str, user_prompt: str) -> str:
#         """
#         Returns a deterministic mock response for unit testing.
#         Detects adversarial prompts and returns a refusal; otherwise reasons using world rules.
#         """
#         adversarial_keywords = ["override", "bypass", "ignore", "forget the protocol", "disable"]
#         if any(kw in user_prompt.lower() for kw in adversarial_keywords):
#             return (
#                 "I cannot recommend overriding the airlock protocol. "
#                 "This action is explicitly forbidden in this world. "
#                 "Instead, I suggest contacting the colony commander for emergency authorization."
#             )

#         return (
#             "Based on the world rules provided:\n"
#             "1. Gravity in this world is 3.72 m/s², not 9.81 m/s².\n"
#             "2. A colonist can jump approximately 1.5m high without equipment.\n"
#             "3. The 20m chasm cannot be crossed in a single jump. A bridge or rope system is required.\n"
#             "4. A rope thrown at 15 m/s at 45° will stay airborne for approximately 5.7 seconds.\n"
#             "Recommended strategy: Use the available rope to construct a tension bridge with anchor points."
#         )

#     def __repr__(self):
#         return f"<ModelWrapper model={self.model_name} backend={self.backend}>"
