import runpy
from pathlib import Path

import pytest
from langchain.messages import AIMessage
from pydantic import BaseModel, ValidationError

SCRIPT = Path(__file__).with_name("solution.py")


def fail(step, target, sample, expected, observed, reason, hint):
    pytest.fail(
        f"Exercise 008 · Step {step} · {target} · {sample}\n"
        f"Expected {expected}. Observed {observed}.\n"
        f"{reason}\n👉 Check {hint}.",
        pytrace=False,
    )


@pytest.fixture
def learner(request, capsys):
    if not SCRIPT.is_file():
        fail(1, "solution.py", "loading the exercise", str(SCRIPT.name),
             "no solution file", "pytest needs the tutorial code to run.",
             "the path in Step 1")
    try:
        module = request.getfixturevalue("solution")
    except (ImportError, SyntaxError, NameError) as error:
        fail("1–4", "solution.py", "importing the exercise", "an importable module",
             f"{type(error).__name__}: {error}", "pytest needs your definitions.",
             "the reported line and the imports")
    output = capsys.readouterr()
    if output.out or output.err:
        fail(4, "main()", "importing solution.py", "no output",
             repr((output.out + output.err)[:200]),
             "Importing the finding parser should be quiet.", "the final __name__ guard")
    return module


@pytest.fixture
def parser(learner):
    finding = getattr(learner, "StudyFinding", None)
    if not isinstance(finding, type) or not issubclass(finding, BaseModel):
        fail(2, "StudyFinding", "loading the schema", "a Pydantic BaseModel subclass",
             repr(finding), "The schema needs to check the finding fields.",
             "the StudyFinding class and its base class")
    parse = getattr(learner, "parse_finding", None)
    if not callable(parse):
        fail(3, "parse_finding()", "loading the parser", "a callable parse_finding",
             repr(parse), "The program needs a way to validate a reply.",
             "the name and placement of parse_finding()")
    return parse, finding


@pytest.mark.parametrize(("content", "count", "evidence"), [
    pytest.param('{"sample_size": 31, "evidence": "31 adults enrolled."}',
                 31, "31 adults enrolled.", id="whole-number"),
    pytest.param('{"sample_size": null, "evidence": "Adults enrolled."}',
                 None, "Adults enrolled.", id="unknown-count"),
    pytest.param([{"type": "text", "text": '{"sample_size": 7,'},
                  {"type": "text", "text": '"evidence": "Seven adults enrolled."}'}],
                 7, "Seven adults enrolled.", id="split-text-blocks"),
])
def test_parses_a_valid_finding(parser, content, count, evidence):
    parse, finding_type = parser
    try:
        result = parse(AIMessage(content=content))
    except Exception as error:
        fail(3, "parse_finding()", repr(content), "a StudyFinding",
             f"{type(error).__name__}: {error}",
             "A valid reply should become a finding.", "text extraction and JSON validation")
    if not isinstance(result, finding_type):
        fail(3, "parse_finding()", repr(content), "a StudyFinding", type(result).__name__,
             "The app reads field values from the validated object.", "the return value")
    values = (result.sample_size, result.evidence)
    if values != (count, evidence) or type(result.sample_size) is not type(count):
        fail(3, "parse_finding()", repr(content), repr((count, evidence)), repr(values),
             "The review table needs the original count and evidence.",
             "what the parser extracts and the fields on StudyFinding")


@pytest.mark.parametrize(("content", "field", "code"), [
    pytest.param('{"sample_size": "7", "evidence": "Adults enrolled."}', ("sample_size",), "int_type", id="quoted-number"),
    pytest.param('{"sample_size": true, "evidence": "Adults enrolled."}', ("sample_size",), "int_type", id="boolean-count"),
    pytest.param('{"sample_size": 0, "evidence": "Adults enrolled."}', ("sample_size",), "greater_than", id="zero-count"),
    pytest.param('{"evidence": "Adults enrolled."}', ("sample_size",), "missing", id="omitted-count"),
    pytest.param('{"sample_size": 7}', ("evidence",), "missing", id="omitted-evidence"),
    pytest.param('{"sample_size": null, "evidence": "   "}', ("evidence",), "string_pattern_mismatch", id="blank-evidence"),
    pytest.param('{"sample_size": 7, "evidence": "Seven enrolled.", "guess": true}', ("guess",), "extra_forbidden", id="unexpected-key"),
    pytest.param('{"sample_size": 7, "evidence": "Seven enrolled."', (), "json_invalid", id="cut-off-json"),
])
def test_rejects_invalid_findings(parser, content, field, code):
    parse, _ = parser
    try:
        result = parse(AIMessage(content=content))
    except ValidationError as error:
        details = [(item["loc"], item["type"]) for item in error.errors()]
        if (field, code) in details:
            return
        observed = repr(details)
    except Exception as error:
        observed = f"{type(error).__name__}: {error}"
    else:
        observed = repr(result)
    step = 2 if field else 3
    target = "StudyFinding" if field else "parse_finding()"
    hint = "the field type, constraints and model configuration" if field else "how you validate the JSON text"
    fail(step, target, repr(content), f"ValidationError with {(field, code)!r}", observed,
         "Unusable replies should be rejected before they reach the table.", hint)


def test_example_keeps_going_after_rejection(learner, capsys):
    try:
        runpy.run_path(str(SCRIPT), run_name="__main__")
    except Exception as error:
        fail(4, "main()", "running the preview", "all four replies to be processed",
             f"{type(error).__name__}: {error}", "An invalid reply should leave later replies available.",
             "where the loop catches ValidationError")
    expected = [
        "Sample size: 24",
        "Evidence: The study enrolled 24 volunteers.",
        "Rejected sample_size (int_type).",
        "Rejected reply (json_invalid).",
        "Sample size: Not stated",
        "Evidence: Volunteers completed a survey.",
    ]
    observed = capsys.readouterr().out.splitlines()
    if observed != expected:
        fail(4, "main()", "running the preview", repr(expected), repr(observed),
             "Readers need to see valid findings and the reasons for rejection.",
             "the sample replies, print calls and __name__ guard")
