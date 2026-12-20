import runpy
from ast import literal_eval
from pathlib import Path

import pytest
from langchain_core.runnables import RunnableLambda
from langchain_core.runnables.passthrough import RunnableAssign

SCRIPT = Path(__file__).with_name("solution.py")
SAMPLES = [
    {"source": "paper-a", "page": 7, "excerpt": "Recall\n improved."},
    {"source": "paper-b", "page": 2, "excerpt": "Recall improved."},
]


def fail(step, target, case, expected, observed, reason, hint):
    pytest.fail(
        f"Exercise 012 · Step {step} · {target} · {case}\n"
        f"Expected {expected}. Observed {observed}.\n"
        f"{reason}\n👉 Check {hint}.",
        pytrace=False,
    )


@pytest.fixture
def learner(request, capsys):
    if not SCRIPT.is_file():
        fail(
            1, "solution.py", "loading the exercise",
            "src/exercise/exercise_12/solution.py", "a missing file",
            "The checks need your functions.", "the path in the first action",
        )
    try:
        module = request.getfixturevalue("solution")
    except (SyntaxError, ImportError, NameError) as error:
        fail(
            "1–4", "solution.py", "importing the file", "an importable module",
            f"{type(error).__name__}: {error}", "The checks have to load your functions.",
            "the reported line against the corresponding code block",
        )
    output = capsys.readouterr()
    if output.out or output.err:
        fail(
            4, "solution.py", "importing the file", "a quiet import",
            repr((output.out + output.err)[:200]),
            "The demo should run when you launch the file.", "the final __name__ guard",
        )
    return module


def definition(learner, name, step):
    function = getattr(learner, name, None)
    if not callable(function):
        fail(
            step, f"{name}()", "loading the definition", "a function",
            "a missing name" if function is None else type(function).__name__,
            "The checks need this function to run the exercise.", f"the def line for {name}",
        )
    return function


def build(learner):
    builder = definition(learner, "build_record_chain", 3)
    try:
        chain = builder()
    except (NameError, TypeError, AttributeError, ValueError) as error:
        fail(
            3, "build_record_chain()", "building the chain", "a Runnable from assign()",
            f"{type(error).__name__}: {error}", "The caller needs a chain to invoke.",
            "the RunnableLambda wrapper and the keyword passed to assign()",
        )
    if not isinstance(chain, RunnableAssign):
        fail(
            3, "build_record_chain()", "building the chain", "a Runnable from assign()",
            type(chain).__name__, "The assignment merges the new field with the input record.",
            "what you return from build_record_chain()",
        )
    return chain


@pytest.mark.parametrize(
    ("excerpt", "expected"),
    [("  Café\t\n recall:  12.  ", "Café recall: 12."), (" \t\n", ""), ("Same text.", "Same text.")],
    ids=["mixed-whitespace", "blank", "already-clean"],
)
def test_prepare_excerpt_returns_clean_text(learner, excerpt, expected):
    prepare = definition(learner, "prepare_excerpt", 2)
    record = {"excerpt": excerpt}
    try:
        result = prepare(record)
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        fail(
            2, "prepare_excerpt()", f"excerpt {excerpt!r}", repr(expected),
            f"{type(error).__name__}: {error}", "The chain needs a cleaned string.",
            "the excerpt lookup and the split() and join() calls",
        )
    if result != expected or record != {"excerpt": excerpt}:
        fail(
            2, "prepare_excerpt()", f"excerpt {excerpt!r}",
            f"{expected!r} and the original input", f"result {result!r}, input {record!r}",
            "Search needs normalized whitespace and reviewers need the original excerpt.",
            "that split() takes no argument and join() puts one space between the pieces",
        )


def test_missing_excerpt_reports_the_missing_key(learner):
    prepare = definition(learner, "prepare_excerpt", 2)
    try:
        result = prepare({"source": "paper-c"})
    except KeyError as error:
        if error.args == ("excerpt",):
            return
        observed = f"KeyError {error.args!r}"
    except (AttributeError, TypeError, ValueError) as error:
        observed = f"{type(error).__name__}: {error}"
    else:
        observed = f"the returned value {result!r}"
    fail(
        2, "prepare_excerpt()", "input {'source': 'paper-c'}", "KeyError for 'excerpt'",
        observed, "A record needs an excerpt before the helper can prepare it.",
        "the lookup for record['excerpt']",
    )


def test_chain_enriches_each_record_and_keeps_extra_fields(learner):
    chain = build(learner)
    for original, clean in [
        ({"source": "paper-c", "page": 3, "section": "Methods", "excerpt": "Two\t groups."},
         "Two groups."),
        ({"source": "paper-d", "page": 8, "version": 2, "excerpt": "  Follow-up:\n six weeks."},
         "Follow-up: six weeks."),
    ]:
        record = original.copy()
        expected = {**original, "clean_excerpt": clean}
        try:
            result = chain.invoke(record)
        except Exception as error:
            error.add_note(f"Exercise 012 · Step 3 · build_record_chain().invoke({original!r})")
            raise
        if result != expected or record != original or result is record:
            fail(
                3, "build_record_chain()", repr(original),
                f"a new record {expected!r} and the original input",
                f"result {result!r}, input {record!r}, same object {result is record}",
                "Each result needs its own source details, including extra fields.",
                "that assign() receives the complete original dictionary",
            )


def test_chain_refreshes_a_stale_clean_excerpt(learner):
    chain = build(learner)
    original = {"source": "paper-e", "excerpt": "Updated\n excerpt.", "clean_excerpt": "Old text."}
    record = original.copy()
    result = chain.invoke(record)
    expected = {**original, "clean_excerpt": "Updated excerpt."}
    if result != expected or record != original:
        fail(
            3, "build_record_chain()", repr(original), f"{expected!r} and the original input",
            f"result {result!r}, input {record!r}",
            "The clean field in the returned record should reflect the current excerpt.",
            "that the cleanup reads excerpt and assign() writes clean_excerpt",
        )


def printed_records(capsys):
    lines = capsys.readouterr().out.strip().splitlines()
    try:
        return [literal_eval(line) for line in lines]
    except (SyntaxError, ValueError):
        return lines


def test_main_prints_results_from_one_chain(learner, monkeypatch, capsys):
    main = definition(learner, "main", 4)
    definition(learner, "build_record_chain", 3)
    builds = []
    inputs = []

    def prepare(record):
        inputs.append(record.copy())
        return {**record, "clean_excerpt": f"Chain result {len(inputs)}"}

    def build_record_chain():
        builds.append(True)
        return RunnableLambda(prepare)

    monkeypatch.setattr(learner, "build_record_chain", build_record_chain)
    try:
        main()
    except (AttributeError, KeyError, NameError, TypeError, ValueError) as error:
        fail(
            4, "main()", "running both sample records", "two printed chain results",
            f"{type(error).__name__}: {error}", "Both inputs should go through your chain.",
            "the build_record_chain(), invoke(), and print() calls",
        )
    expected = [
        {**sample, "clean_excerpt": f"Chain result {index}"}
        for index, sample in enumerate(SAMPLES, start=1)
    ]
    result = printed_records(capsys)
    if len(builds) != 1 or inputs != SAMPLES or result != expected:
        fail(
            4, "main()", "running both sample records",
            f"one build, two invocations, and {expected!r}",
            f"{len(builds)} builds, inputs {inputs!r}, printed results {result!r}",
            "The printed rows should come from invoking the same chain twice.",
            "that you print the value each invoke() call returns",
        )


def test_script_shows_original_and_cleaned_text(learner, capsys):
    definition(learner, "main", 4)
    try:
        runpy.run_path(str(SCRIPT), run_name="__main__")
    except Exception as error:
        error.add_note("Exercise 012 · Step 4 · main() · running solution.py as a script")
        raise
    result = printed_records(capsys)
    expected = [{**sample, "clean_excerpt": "Recall improved."} for sample in SAMPLES]
    if result != expected:
        fail(
            4, "main()", "running solution.py", repr(expected), repr(result),
            "The example should show clean text beside both original sources.",
            "the script guard and what you pass to each print() call",
        )
