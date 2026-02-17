import pytest
from ..mock_model import MockAIModel
from ..evaluators import exact_match, f1_score


def test_mock_repeat_behavior():
    model = MockAIModel()
    out = model.generate("repeat: Hello world")
    assert out == "Hello world"
    assert exact_match("Hello world", out)


def test_mock_empty_response():
    model = MockAIModel()
    out = model.generate("please return empty")
    assert out == ""
    assert exact_match("", out)


def test_mock_error_raises():
    model = MockAIModel()
    with pytest.raises(RuntimeError):
        model.generate("error: boom")


def test_mock_default_transformation():
    model = MockAIModel()
    out = model.generate("Some Prompt")
    assert out.startswith("MOCK-RESPONSE:")
    # f1 should be > 0 for overlapping tokens
    score = f1_score("Some Prompt", out)
    assert score > 0


def test_f1_perfect_match():
    assert f1_score("The quick brown fox", "The quick brown fox") == 1.0


def test_f1_partial_match():
    score = f1_score("the quick brown fox", "quick brown")
    assert 0 < score < 1.0

