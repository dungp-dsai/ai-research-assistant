import runpy
from pathlib import Path

import pytest
from langchain.messages import AIMessage

EMPTY = "Empty response."
MALFORMED = "Expected one line in the form 'Answer: <text>'."
SCRIPT = Path(__file__).with_name("solution.py")


def fail(step, function, case, expected, observed, reason, hint):
    pytest.fail(
        f"Exercise 007 · Step {step} · {function} · {case}\n"
        f"Expected {expected}. Observed {observed}.\n"
        f"{reason}\n👉 Check {hint}.",
        pytrace=False,
    )


@pytest.fixture
def learner(request, capsys):
    if not SCRIPT.is_file():
        fail(1, "solution.py", "loading the exercise", f"a file at {SCRIPT.name}",
             "no solution file", "pytest needs the file to import the tutorial code.",
             "the path in Step 1")
    try:
        module = request.getfixturevalue("solution")
    except (ImportError, SyntaxError, NameError) as error:
        fail("1–3", "solution.py", "importing the file", "an importable module",
             f"{type(error).__name__}: {error}", "pytest needs your definitions.",
             "the reported line and the imports in Step 1")
    output = capsys.readouterr()
    if output.out or output.err:
        fail(3, "main()", "importing the file", "no printed output",
             f"{(output.out + output.err)[:160]!r}",
             "The demo should start only when the file is run as a script.",
             "the final __name__ guard")
    return module


@pytest.fixture
def parse(learner):
    function = getattr(learner, "parse_answer", None)
    if not callable(function):
        fail(2, "parse_answer()", "loading the parser", "a callable parse_answer",
             "no callable with that name", "The review table needs a parser.",
             "the name and placement of the function in Step 2")
    return function


@pytest.mark.parametrize(("content", "expected"), [
    pytest.param("  Answer: Site: Toronto  ", "Site: Toronto", id="keeps-inner-colon"),
    pytest.param("Answer: Not stated.", "Not stated.", id="missing-evidence-is-valid"),
    pytest.param(
        [{"type": "text", "text": "Answer: "}, {"type": "text", "text": "31 volunteers."}],
        "31 volunteers.",
        id="joins-text-blocks",
    ),
])
def test_parses_valid_answers(parse, content, expected):
    try:
        observed = parse(AIMessage(content=content))
    except Exception as error:
        observed = f"{type(error).__name__}: {error}"
    if observed != expected:
        fail(2, "parse_answer()", f"parsing {content!r}", repr(expected), repr(observed),
             "The review table needs the answer text.",
             "what invoke() extracts and where partition() splits the text")


@pytest.mark.parametrize(("content", "expected"), [
    pytest.param("", EMPTY, id="empty"),
    pytest.param(" \n\t", EMPTY, id="whitespace"),
    pytest.param([{"type": "reasoning", "reasoning": "Draft thought."}], EMPTY, id="no-visible-text"),
    pytest.param("There were 31 volunteers.", MALFORMED, id="wrong-format"),
    pytest.param("Answer:  ", MALFORMED, id="missing-value"),
    pytest.param("Answer: 31 volunteers.\nMore details follow.", MALFORMED, id="extra-line"),
])
def test_reports_unusable_answers(parse, content, expected):
    try:
        result = parse(AIMessage(content=content))
    except ValueError as error:
        if str(error) == expected:
            return
        observed = f"ValueError({str(error)!r})"
    except Exception as error:
        observed = f"{type(error).__name__}: {error}"
    else:
        observed = f"a return value of {result!r}"
    fail(2, "parse_answer()", f"parsing {content!r}", f"ValueError({expected!r})", observed,
         "The caller uses the error to explain why it could not display the answer.",
         "the empty-text check and the one-line Answer format check")


def test_script_continues_after_bad_replies(learner, capsys):
    try:
        runpy.run_path(str(SCRIPT), run_name="__main__")
    except Exception as error:
        fail(3, "main()", "running the four sample replies", "the demo to finish",
             f"{type(error).__name__}: {error}",
             "A bad reply should leave the remaining replies available.",
             "whether try and except are inside the loop")
    observed = capsys.readouterr().out.splitlines()
    expected = [
        "24 volunteers.",
        f"Cannot display answer: {EMPTY}",
        f"Cannot display answer: {MALFORMED}",
        "Not stated.",
    ]
    if observed != expected:
        fail(3, "main()", "running the four sample replies", repr(expected), repr(observed),
             "The demo should show each result and continue after both errors.",
             "the sample replies, the print calls and the final __name__ guard")
