import runpy
from ast import literal_eval
from pathlib import Path
from threading import Barrier, BrokenBarrierError

import pytest
from langchain_core.runnables import RunnableLambda, RunnableParallel

SCRIPT = Path(__file__).with_name("solution.py")
COMPLETE = "Objective: Compare two reading schedules.\nLimitations: One classroom."
INCOMPLETE = "Objective: Measure reading time."


def fail(step, target, case, expected, observed, reason, hint):
    pytest.fail(
        f"Exercise 011 · Step {step} · {target} · {case}\n"
        f"Expected {expected}. Observed {observed}.\n"
        f"{reason}\n👉 Check {hint}.",
        pytrace=False,
    )


@pytest.fixture
def learner(request, capsys):
    if not SCRIPT.is_file():
        fail(
            1, "solution.py", "loading the exercise",
            "src/exercise/exercise_11/solution.py", "a missing file",
            "The checks need your definitions.", "the path in the first action",
        )
    try:
        module = request.getfixturevalue("solution")
    except (SyntaxError, NameError, ImportError) as error:
        fail(
            "1–4", "solution.py", "importing the file", "an importable module",
            f"{type(error).__name__}: {error}", "The checks need to load your functions.",
            "the reported line against the corresponding code block",
        )
    output = capsys.readouterr()
    if output.out or output.err:
        fail(
            4, "solution.py", "importing the file", "a quiet import",
            repr((output.out + output.err)[:200]),
            "Importing should only make the functions available.", "the final __name__ guard",
        )
    return module


def definition(learner, name, step):
    function = getattr(learner, name, None)
    if not callable(function):
        fail(
            step, f"{name}()", "loading the definition", "a function",
            "a missing name" if function is None else type(function).__name__,
            "The next part of the review depends on this function.", f"the def line for {name}",
        )
    return function


def build(learner):
    builder = definition(learner, "build_review", 3)
    try:
        review = builder()
    except (NameError, TypeError, ValueError) as error:
        fail(
            3, "build_review()", "building a review", "a RunnableParallel",
            f"{type(error).__name__}: {error}",
            "The review needs two named branches to invoke.", "the imports and the branch arguments",
        )
    if not isinstance(review, RunnableParallel):
        fail(
            3, "build_review()", "building a review", "a RunnableParallel", type(review).__name__,
            "The caller needs one Runnable that sends its input to both branches.",
            "the value returned by build_review()",
        )
    return review


@pytest.mark.parametrize(
    ("abstract", "label", "expected"),
    [
        ("  Limitations : Scope: one room.  \r\nObjective: Measure recall.", "Limitations",
         "Scope: one room."),
        ("Objective: Measure recall.\nLimitations: \t", "Limitations", None),
        ("Prior Objective: Compare scores.", "Objective", None),
        ("Limitations\nObjective: Measure recall.", "Limitations", None),
    ],
    ids=["preserve-inner-colon", "blank", "similar-heading", "missing-separator"],
)
def test_extract_reads_only_the_requested_field(learner, abstract, label, expected):
    extract = definition(learner, "extract_field", 2)
    case = f"label {label!r} in {abstract!r}"
    try:
        result = extract(abstract, label)
    except (TypeError, ValueError, AttributeError) as error:
        fail(
            2, "extract_field()", case, repr(expected), f"{type(error).__name__}: {error}",
            "The branch needs the text after the first colon or None.",
            "how partition splits the line and what happens if its separator is empty",
        )
    if result != expected:
        fail(
            2, "extract_field()", case, repr(expected), repr(result),
            "The review depends on the value from the exact heading.",
            "the separator, heading comparison, and returned text",
        )


@pytest.mark.parametrize(
    ("abstract", "expected"),
    [
        ("Limitations: Follow-up lasted a week.\nObjective: Compare recall.",
         {"objective": "Compare recall.", "limitations": "Follow-up lasted a week."}),
        ("Limitations: One class.",
         {"objective": None, "limitations": "One class."}),
    ],
    ids=["reversed-lines", "missing-objective"],
)
def test_review_returns_both_named_results(learner, abstract, expected):
    review = build(learner)
    try:
        result = review.invoke(abstract)
    except Exception as error:
        error.add_note(f"Exercise 011 · Step 3 · build_review().invoke({abstract!r})")
        raise
    if result != expected:
        fail(
            3, "build_review()", repr(abstract), repr(expected), repr(result),
            "Each output key needs its own extraction result, including a missing value.",
            "the label passed to each branch and the names in RunnableParallel",
        )


def test_both_branches_receive_the_input_and_can_start_together(learner, monkeypatch):
    definition(learner, "extract_field", 2)
    barrier = Barrier(2, timeout=3)
    abstract = "One abstract for both branches."

    def extract_field(branch_input, label):
        barrier.wait()
        return label, branch_input

    monkeypatch.setattr(learner, "extract_field", extract_field)
    review = build(learner)
    expected = {"objective": ("Objective", abstract), "limitations": ("Limitations", abstract)}
    try:
        result = review.invoke(abstract)
    except BrokenBarrierError:
        fail(
            3, "build_review()", repr(abstract), "both branches to start",
            "a branch timed out waiting for its partner",
            "Each branch should be able to start before the other finishes.",
            "that each extractor is a separate RunnableParallel branch",
        )
    if result != expected:
        fail(
            3, "build_review()", repr(abstract), repr(expected), repr(result),
            "Both branches should receive the original abstract and their own label.",
            "the input each branch passes to extract_field()",
        )


def printed_results(capsys):
    lines = capsys.readouterr().out.strip().splitlines()
    try:
        return [literal_eval(line) for line in lines]
    except (SyntaxError, ValueError):
        return lines


def test_main_invokes_one_review_for_each_sample(learner, monkeypatch, capsys):
    main = definition(learner, "main", 4)
    definition(learner, "build_review", 3)
    builds = []
    inputs = []

    def invoke(abstract):
        inputs.append(abstract)
        return {"objective": f"Reply {len(inputs)}", "limitations": None}

    def build_review():
        builds.append(True)
        return RunnableLambda(invoke)

    monkeypatch.setattr(learner, "build_review", build_review)
    try:
        main()
    except (AttributeError, NameError, TypeError, ValueError) as error:
        fail(
            4, "main()", "running with a test review", "two printed review dictionaries",
            f"{type(error).__name__}: {error}", "The example needs to run both sample abstracts.",
            "the build_review(), invoke(), and print() calls",
        )
    result = printed_results(capsys)
    expected = [
        {"objective": "Reply 1", "limitations": None},
        {"objective": "Reply 2", "limitations": None},
    ]
    if len(builds) != 1 or inputs != [COMPLETE, INCOMPLETE] or result != expected:
        fail(
            4, "main()", "reviewing both sample abstracts",
            f"one review, two invocations, and {expected!r}",
            f"{len(builds)} builds, inputs {inputs!r}, printed results {result!r}",
            "The printed values should come from the Runnable for both inputs.",
            "that you build the review once and print what each invoke() returns",
        )


def test_script_prints_both_review_results(learner, capsys):
    definition(learner, "main", 4)
    try:
        runpy.run_path(str(SCRIPT), run_name="__main__")
    except Exception as error:
        error.add_note("Exercise 011 · Step 4 · main() · running solution.py as a script")
        raise
    result = printed_results(capsys)
    expected = [
        {"objective": "Compare two reading schedules.", "limitations": "One classroom."},
        {"objective": "Measure reading time.", "limitations": None},
    ]
    if result != expected:
        fail(
            4, "main()", "running solution.py", repr(expected), repr(result),
            "The example should show both results even when one field is absent.",
            "the script guard and what each print() receives",
        )
