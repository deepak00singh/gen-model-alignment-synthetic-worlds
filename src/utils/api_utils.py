import time
import os
import logging

logger = logging.getLogger(__name__)


def parse_keys_from_env(env_var: str) -> list:
    """
    Reads a comma-separated list of API keys from an environment variable.
    Strips whitespace and filters out blank entries.

    Example .env:
        GEMINI_API_KEY=key1,key2,key3

    Usage:
        keys = parse_keys_from_env("GEMINI_API_KEY")
    """
    raw = os.getenv(env_var, "")
    keys = [k.strip() for k in raw.split(",") if k.strip()]
    if not keys:
        logger.warning(f"No keys found in environment variable '{env_var}'.")
    else:
        logger.info(f"Loaded {len(keys)} key(s) from '{env_var}'.")
    return keys


def execute_with_key_rotation(api_keys: list, func, *args, **kwargs):
    """
    Tries `func(key, *args, **kwargs)` for each key in `api_keys` in order.
    Rotates to the next key on quota (429) or auth (401/403) errors.
    A 1-second back-off is applied between key rotations.

    :param api_keys: List of API keys to rotate through (parsed from .env).
    :param func:     Callable that accepts the API key as its FIRST positional
                     argument, followed by any extra *args / **kwargs.
    :returns:        Whatever `func` returns on success.
    :raises Exception: When all keys are exhausted without a successful call.
    """
    if not api_keys:
        raise Exception("No API keys provided to execute_with_key_rotation.")

    last_exception = None

    for i, key in enumerate(api_keys):
        masked = f"{key[:6]}...{key[-4:]}" if len(key) > 10 else "****"
        logger.info(f"[Key Rotation] Trying key {i + 1}/{len(api_keys)} ({masked})")
        try:
            # Pass the key as the first positional argument
            return func(key, *args, **kwargs)

        except Exception as e:
            error_msg = str(e).lower()
            last_exception = e

            is_quota_error = any(token in error_msg for token in (
                "429", "quota", "rate limit", "resource exhausted", "too many requests"
            ))
            is_auth_error = any(token in error_msg for token in (
                "401", "403", "unauthorized", "permission denied", "invalid api key",
                "api key not valid", "forbidden"
            ))

            if is_quota_error or is_auth_error:
                reason = "Quota/rate-limit" if is_quota_error else "Auth failure"
                logger.warning(
                    f"[Key Rotation] Key {i + 1}/{len(api_keys)} rejected — {reason} ({masked}). "
                    f"{'Rotating to next key…' if i + 1 < len(api_keys) else 'No more keys.'}"
                )
                if i + 1 < len(api_keys):
                    time.sleep(1)  # brief back-off before next key
                continue
            else:
                # Non-auth/quota error — surface immediately, no point rotating
                logger.error(f"[Key Rotation] Non-retryable error with key {i + 1}: {e}")
                raise

    logger.error("[Key Rotation] All API keys exhausted without a successful response.")
    if last_exception:
        raise last_exception
    raise Exception("All API keys exhausted — no successful response.")

