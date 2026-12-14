"""Check Exercise 004 with real LangChain templates and a local preview."""

import runpy
import sys
from pathlib import Path

import pytest
from langchain_core.prompts import PromptTemplate

DEMO_RULE = 'If the abstract omits the answer, say "Not stated".'
DEMO_ABSTRACTS = ("Eight teams took part in the study.", "The study lasted six weeks.")
DEMO_QUESTION = "How many teams took part?"

FEEDBACK = {
    1: (
        "solution.py",
        "Python needs this file to load the preview.",
        "Check the file path and any reported line.",
    ),
    2: (
        "build_prompt()",
        "The preview needs a template it can fill for each paper.",
        "Check the function signature, return type and two required fields.",
    ),
    3: (
        "build_prompt()",
        "Reviewers need to see the exact text they would send.",
        "Check the three-line layout and both rendering interfaces.",
    ),
    4: (
        "build_prompt()",
        "A paper or rule can contain braces and whitespace that are part of the evidence.",
        "Check that each supplied value is inserted as literal text.",
    ),
    5: (
        "build_prompt()",
        "A missing field makes the preview incomplete.",
        "Check how the template handles omitted inputs in Step 5.",
    ),
    6: (
        "build_prompt()",
        "A later paper or batch can have different inputs or a different rule.",
        "Check that renders leave the earlier template and rule intact.",
    ),
    7: (
        "main()",
        "The reviewer needs two local previews from the same template.",
        "Check main() and the preview steps, including what happens on import.",
    ),
}


def fail(step, case, difference):
    location, reason, hint = FEEDBACK[step]
    raise pytest.fail.Exception(
        f"Exercise 004 · Step {step} · {location} · {case}\n" f"{difference}\n{reason}\n👉 {hint}",
        pytrace=False,
    ) from None


def error_name(error):
    line = getattr(error, "lineno", None)
    trace = error.__traceback__
    while trace:
        if Path(trace.tb_frame.f_code.co_filename).name == "solution.py":
            line = trace.tb_lineno
        trace = trace.tb_next
    return type(error).__name__ + (f" at solution.py line {line}" if line else "")


@pytest.fixture
def lesson(request, monkeypatch, capsys, socket_disabled):
    if not Path(__file__).with_name("solution.py").is_file():
        fail(
            1, "Opening the exercise", "Expected solution.py beside README.md. The file is missing."
        )
    monkeypatch.setattr(sys, "argv", ["solution.py"])
    capsys.readouterr()
    try:
        module = request.getfixturevalue("solution")
    except (Exception, SystemExit) as exc:
        step = 1 if isinstance(exc, (SyntaxError, ImportError)) else 7
        fail(step, "Importing solution.py", f"Expected a reusable module. Got {error_name(exc)}.")
    output = capsys.readouterr()
    if output.out or output.err:
        fail(7, "Importing solution.py", "Expected a quiet import. The module printed output.")
    if not callable(getattr(module, "build_prompt", None)):
        fail(2, "Loading solution.py", "Expected a callable build_prompt. None was found.")
    return module


def build(lesson, rule, case, *, step=2):
    try:
        prompt = lesson.build_prompt(rule)
    except (Exception, SystemExit) as exc:
        fail(step, case, f"Expected a PromptTemplate. Building it raised {error_name(exc)}.")
    if not isinstance(prompt, PromptTemplate):
        fail(2, case, f"Expected LangChain PromptTemplate. Got {type(prompt).__name__}.")
    if sorted(prompt.input_variables) != ["abstract", "question"]:
        count = len(prompt.input_variables)
        missing = [name for name in ("abstract", "question") if name not in prompt.input_variables]
        detail = f" Missing required fields: {', '.join(missing)}." if missing else ""
        fail(
            step,
            case,
            f"Expected only abstract and question as required inputs. Found {count}.{detail}",
        )
    return prompt


def expected_text(rule, abstract, question):
    return f"{rule}\nAbstract: {abstract}\nQuestion: {question}"


def check_text(result, expected, step, case, method):
    if result == expected:
        return
    if not isinstance(result, str):
        fail(step, case, f"Expected {method} to produce text. Got {type(result).__name__}.")
    index = next(
        (i for i, (a, b) in enumerate(zip(result, expected)) if a != b),
        min(len(result), len(expected)),
    )
    want = repr(expected[index : index + 1]) if index < len(expected) else "end of prompt"
    got = repr(result[index : index + 1]) if index < len(result) else "end of prompt"
    context = expected[max(0, index - 12) : index + 12]
    fail(
        step,
        case,
        f"At character {index+1}, {method} should give {want}. Got {got}. Expected text near there: {context!r}.",
    )


def render(prompt, values, method):
    if method == "format":
        return prompt.format(**values)
    return prompt.invoke(values).to_string()


def check_render(prompt, rule, abstract, question, step, case):
    for method in ("format", "invoke"):
        try:
            preview = render(prompt, {"abstract": abstract, "question": question}, method)
        except (Exception, SystemExit) as exc:
            fail(
                step,
                case,
                f"Expected {method} to render both supplied inputs. Got {error_name(exc)}.",
            )
        check_text(preview, expected_text(rule, abstract, question), step, case, method)


def test_renders_with_both_template_interfaces(lesson):
    rule = "Use the study only."
    case = "The abstract and question are both present"
    check_render(build(lesson, rule, case), rule, "N = 200", "Sample size?", 3, case)


@pytest.mark.parametrize(
    "rule,abstract,question",
    [
        (
            'Say "{missing}" for gaps in {abstract}.',
            "Résumé: {question}\nN = {{5}}",
            "What is {N}?",
        ),
        ("  Use only this study.\nKeep the score.\t", " \t結果\n精度 = 85% ", "\tWhat changed?\n  "),
        ("", "", ""),
    ],
    ids=["literal-braces", "whitespace-and-unicode", "empty-strings"],
)
def test_preserves_all_supplied_text(lesson, rule, abstract, question, request):
    case = request.node.callspec.id.replace("-", " ")
    check_render(build(lesson, rule, case, step=4), rule, abstract, question, 4, case)


@pytest.mark.parametrize("method", ["format", "invoke"])
@pytest.mark.parametrize(
    "values",
    [
        {},
        {"question": "Which model?"},
        {"abstract": "N = 9"},
    ],
    ids=["both-missing", "missing-abstract", "missing-question"],
)
def test_an_omitted_field_raises_key_error(lesson, method, values):
    fields = " and ".join(name for name in ("abstract", "question") if name not in values)
    case = f"{method} with {fields} missing"
    prompt = build(lesson, "Use only the abstract.", case)
    try:
        render(prompt, values, method)
    except KeyError:
        return
    except (Exception, SystemExit) as exc:
        fail(5, case, f"Expected KeyError. Got {error_name(exc)}.")
    fail(5, case, "Expected KeyError. The template returned a normal result.")


def test_new_renders_and_rules_leave_the_first_template_intact(lesson):
    first_rule = 'If missing, say "Unknown".'
    new_rule = 'If missing, say "Not stated".'
    first = build(lesson, first_rule, "First batch")
    for abstract, question in [("N = 200", "Size?"), ("N = 200", "Model?"), ("N = 19", "Size?")]:
        check_render(first, first_rule, abstract, question, 6, "Reuse the first template")
    revised = build(lesson, new_rule, "The reviewer changes the rule")
    check_render(revised, new_rule, "N = 19", "Size?", 6, "Preview after the rule change")
    check_render(first, first_rule, "N = 19", "Size?", 6, "Revisit the earlier template")


def check_demo_output(output, rule, case):
    cursor = 0
    for name, abstract in zip(("Paper A", "Paper B"), DEMO_ABSTRACTS, strict=True):
        expected = expected_text(rule, abstract, DEMO_QUESTION)
        position = output.find(expected, cursor)
        if position < 0:
            observed = (
                "appeared earlier than expected" if expected in output else "was missing or changed"
            )
            fail(7, case, f"Expected the full prompt for {name} next in the output. It {observed}.")
        cursor = position + len(expected)


def run_preview(action, capsys, case):
    capsys.readouterr()
    try:
        action()
    except SystemExit as exc:
        if exc.code not in (None, 0):
            fail(7, case, "Expected a local preview. The program exited with an error.")
    except Exception as exc:
        fail(7, case, f"Expected a local preview. Got {error_name(exc)}.")
    return capsys.readouterr().out


def test_demo_builds_once_and_displays_both_renders(lesson, monkeypatch, capsys):
    case = "Calling main()"
    if not callable(getattr(lesson, "main", None)):
        fail(7, case, "Expected a callable main(). None was found.")
    calls = []
    alternate_rule = "Review this paper for team counts."
    original = lesson.build_prompt

    def observe(rule):
        calls.append(rule)
        return original(alternate_rule)

    monkeypatch.setattr(lesson, "build_prompt", observe)
    output = run_preview(lesson.main, capsys, case)
    if len(calls) != 1:
        fail(7, case, f"Expected one call to build_prompt from main(). Observed {len(calls)}.")
    check_text(calls[0], DEMO_RULE, 7, case, "build_prompt input")
    check_demo_output(output, alternate_rule, case)


def test_script_runs_preview_without_credentials(lesson, monkeypatch, capsys):
    script = Path(lesson.__file__).resolve()
    monkeypatch.setattr(sys, "argv", [str(script)])
    for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_APPLICATION_CREDENTIALS"):
        monkeypatch.delenv(name, raising=False)
    case = "Running solution.py from the project root"
    output = run_preview(lambda: runpy.run_path(str(script), run_name="__main__"), capsys, case)
    check_demo_output(output, DEMO_RULE, case)
