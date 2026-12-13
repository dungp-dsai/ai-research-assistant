"""Shared fixtures for the offline exercises."""

from copy import deepcopy
from importlib import import_module

import pytest


@pytest.fixture
def solution(request, socket_disabled, monkeypatch):
    """Load just this exercise after disabling network access."""
    folder = request.path.parent
    if not (folder / "solution.py").is_file():
        pytest.fail(
            f"Create src/exercise/{folder.name}/solution.py as described in its README.md.",
            pytrace=False,
        )

    monkeypatch.setenv("LANGSMITH_TRACING", "false")
    monkeypatch.setenv("LANGCHAIN_TRACING_V2", "false")
    return import_module(f"src.exercise.{folder.name}.solution")


class ScriptedChat:
    """Record the request as it was sent, even if a history list grows later."""

    def __init__(self, *responses):
        self.responses = iter(responses)
        self.calls = []

    def invoke(self, input):
        self.calls.append(deepcopy(input))
        response = next(self.responses, None)
        if response is None:
            pytest.fail(f"Unexpected model call #{len(self.calls)}")
        if isinstance(response, Exception):
            raise response
        return response


@pytest.fixture
def scripted_model():
    return ScriptedChat
