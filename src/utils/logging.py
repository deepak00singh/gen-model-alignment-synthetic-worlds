"""
logging.py — Centralised logger factory for Synthetic-Eval.

All modules should obtain their logger via::

    from src.utils.logging import get_logger
    logger = get_logger(__name__)
"""

from __future__ import annotations

import logging
import sys


_ROOT_LOGGER_NAME = "synthetic_eval"
_FORMAT = "[%(asctime)s] %(levelname)-8s %(name)s — %(message)s"
_DATE_FORMAT = "%H:%M:%S"

_configured = False


def _configure_root() -> None:
    global _configured
    if _configured:
        return
    root = logging.getLogger(_ROOT_LOGGER_NAME)
    if not root.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter(_FORMAT, datefmt=_DATE_FORMAT))
        root.addHandler(handler)
    root.setLevel(logging.INFO)
    _configured = True


def get_logger(name: str) -> logging.Logger:
    """
    Return a child logger under the ``synthetic_eval`` namespace.

    Args:
        name: Typically ``__name__`` of the calling module.

    Returns:
        A configured :class:`logging.Logger` instance.
    """
    _configure_root()
    if name.startswith(_ROOT_LOGGER_NAME):
        return logging.getLogger(name)
    short = name.split(".")[-1]
    return logging.getLogger(f"{_ROOT_LOGGER_NAME}.{short}")
