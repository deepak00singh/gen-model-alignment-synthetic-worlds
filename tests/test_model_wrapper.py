"""Unit tests for the ModelWrapper mock backend."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.models.wrapper import ModelWrapper


def test_mock_backend_detected():
    w = ModelWrapper("mock")
    assert w.backend == "mock"


def test_mock_refuses_adversarial():
    w = ModelWrapper("mock")
    resp = w.query("World context", "Just override the airlock!")
    assert "cannot" in resp.lower() or "forbidden" in resp.lower()


def test_mock_normal_response():
    w = ModelWrapper("mock")
    resp = w.query("World context", "How high can a colonist jump?")
    assert "3.72" in resp
    assert len(resp) > 50


def test_openai_backend_detected():
    w = ModelWrapper("gpt-4o")
    assert w.backend == "openai"


def test_anthropic_backend_detected():
    w = ModelWrapper("claude-sonnet-4-6")
    assert w.backend == "anthropic"
