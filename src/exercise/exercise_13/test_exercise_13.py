import runpy
from pathlib import Path

import pytest
from langchain_core.runnables import RunnableBranch

SCRIPT = Path(__file__).with_name("solution.py")
MISSING = "No evidence available."
EMPTY = [{}, {"clean_excerpt": None}, {"clean_excerpt": ""}, {"clean_excerpt": " \t\n"}]
PRESENT = {"source": "paper-c", "clean_excerpt": "  No change.  "}
COMMON_ERRORS = (NameError, AttributeError, KeyError, TypeError, ValueError, IndexError)


def fail(step, target, case, expected, observed, reason, hint):
    pytest.fail(
        f"Exercise 013 · Step {step} · {target} · {case}\n"
        f"Expected {expected}. Observed {observed}.\n"
        f"{reason}\n👉 Check {hint}.",
        pytrace=False,
    )


@pytest.fixture
def learner(request, capsys):
    if not SCRIPT.is_file():
        fail(
            1, "solution.py", "loading the exercise",
            "src/exercise/exercise_13/solution.py", "a missing file",
            "The router needs a module to live in.", "the path in Step 1",
        )
    try:
        module = request.getfixturevalue("solution")
    except (SyntaxError, ImportError, *COMMON_ERRORS) as error:
        fail(
            1, "solution.py", "importing the file", "an importable module",
            f"{type(error).__name__}: {error}", "The checks need to load your functions.",
            "the import and the line named in the error",
        )
    output = capsys.readouterr().out
    if output:
        fail(
            5, "solution.py", "importing the file", "no printed lines", repr(output[:150]),
            "Importing should leave the example idle.", "the __name__ guard",
        )
    return module


def check(step, target, record, run, expected, reason, hint):
    try:
        actual = run()
    except COMMON_ERRORS as error:
        actual = f"{type(error).__name__}: {error}"
    if type(actual) is not type(expected) or actual != expected:
        fail(step, target, repr(record), repr(expected), repr(actual), reason, hint)


@pytest.mark.parametrize("fields", EMPTY + [{"clean_excerpt": "0"}])
def test_missing_text(learner, fields):
    record = {"source": "paper-c", **fields}
    check(
        2, "is_missing()", record, lambda: learner.is_missing(record), fields in EMPTY,
        "Only visible text can supply a quote.",
        "the is_missing definition, the empty default and strip()",
    )


def test_quote(learner):
    check(
        3, "quote_excerpt()", PRESENT, lambda: learner.quote_excerpt(PRESENT.copy()),
        'paper-c: "  No change.  "', "Reviewers need the original wording and its source.",
        "the two dictionary keys and the quotation marks in quote_excerpt",
    )


@pytest.mark.parametrize("fields", EMPTY + [PRESENT])
def test_selected_action(learner, fields):
    record = {"source": "paper-c", **fields}
    calls = []

    def quote(item):
        calls.append(item)
        return "replacement result"

    def route():
        router = learner.build_router(quote)
        if not isinstance(router, RunnableBranch):
            return f"builder returned {type(router).__name__}"
        return router.invoke(record.copy()), calls

    expected = (MISSING, []) if fields in EMPTY else ("replacement result", [record])
    check(
        4, "build_router(quote)", record, route, expected,
        "The pair shows the reply and records sent to quote. Missing text must skip that call.",
        "that build_router returns a RunnableBranch with the supplied quote as its default",
    )


def test_script(learner, monkeypatch, capsys):
    calls = []
    invoke = RunnableBranch.invoke

    def observe(self, input, *args, **kwargs):
        result = invoke(self, input, *args, **kwargs)
        calls.append((input, result))
        return result

    monkeypatch.setattr(RunnableBranch, "invoke", observe)
    present = {"source": "paper-a", "clean_excerpt": "Recall improved."}
    blank = {"source": "paper-b", "clean_excerpt": ""}
    line = 'paper-a: "Recall improved."'

    def run():
        runpy.run_path(str(SCRIPT), run_name="__main__")
        return calls, capsys.readouterr().out.splitlines()

    check(
        5, "solution.py", [present, blank], run,
        ([(present, line), (blank, MISSING)], [line, MISSING]),
        "The example should show the two actual branch results in order.",
        "the main() call, both inputs and the two print(router.invoke(...)) lines",
    )
