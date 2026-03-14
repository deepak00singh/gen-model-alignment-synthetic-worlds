"""
conftest.py — Shared pytest configuration and fixtures for Synthetic-Eval tests.
"""

import sys
from pathlib import Path

# Ensure the project root is on the path so `src` is importable
ROOT = Path(__file__).parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
