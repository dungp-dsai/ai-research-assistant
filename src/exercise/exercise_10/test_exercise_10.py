import runpy
from pathlib import Path

import pytest
from langchain.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.prompt_values import ChatPromptValue
from langchain_core.runnables import RunnableLambda, RunnableSequence

SCRIPT = Path(__file__).with_name("solution.py")
VALID = {"abstract": "Nine people took part.", "question": "How many joined?"}


def fail(step, target, case, expected, observed, reason, hint):
    pytest.fail(
        f"Exercise 010 · Step {step} · {target} · {case}\n"
        f"Expected {expected}. Observed {observed}.\n"
        f"{reason}\n👉 Check {hint}.",
        pytrace=False,
    )


@pytest.fixture
def learner(request, capsys):
    if not SCRIPT.is_file():
        fail(
            1, "solution.py", "loading the exercise",
            "src/exercise/exercise_10/solution.py", "a missing file",
            "The checks need your functions.", "the file path in the first action",
        )
    try:
        module = request.getfixturevalue("solution")
    except (SyntaxError, ImportError, NameError) as error:
        fail(
            "1–5", "solution.py", "importing the file", "an importable module",
            f"{type(error).__name__}: {error}", "The functions must load before they can run.",
            "the reported line against the README block",
        )
    output = capsys.readouterr()
    if output.out or output.err:
        fail(
            5, "solution.py", "importing the file", "a quiet import",
            repr((output.out + output.err)[:200]),
            "The example should run only when you start the script.",
            "the final __name__ guard",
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


def build(learner, model):
    builder = definition(learner, "build_chain", 3)
    try:
        chain = builder(RunnableLambda(model))
    except (NameError, TypeError, ValueError) as error:
        fail(
            3, "build_chain()", "supplying a local model Runnable",
            "a constructed sequence", f"{type(error).__name__}: {error}",
            "The caller needs a chain to invoke.", "the sequence arguments and imported names",
        )
    if not isinstance(chain, RunnableSequence):
        fail(
            3, "build_chain()", "supplying a local model Runnable",
            "a RunnableSequence", type(chain).__name__,
            "The sequence passes each result to the following step.", "the return value",
        )
    return chain


def test_validator_trims_both_fields_into_a_new_dictionary(learner):
    validate = definition(learner, "validate_request", 2)
    request = {"abstract": "\tNine people took part.\n", "question": "  How many joined?  "}
    original = request.copy()
    try:
        cleaned = validate(request)
    except Exception as error:
        error.add_note(f"Exercise 010 · Step 2 · validate_request({original!r})")
        raise
    if cleaned != VALID or request != original or cleaned is request:
        fail(
            2, "validate_request()", repr(original),
            f"a new dictionary {VALID!r} and the original input",
            f"result {cleaned!r}, input {request!r}, same object {cleaned is request}",
            "The prompt needs fixed values and the caller can reuse its original request.",
            "how you strip each field and fill cleaned",
        )


def test_sequence_passes_clean_prompt_to_supplied_model_and_returns_text(learner):
    received = []

    def model(prompt_value):
        received.append([(message.type, message.content) for message in prompt_value.to_messages()])
        return AIMessage(content="Nine participants.")

    request = {"abstract": "  Nine people took part. ", "question": "\tHow many joined? "}
    expected = [[
        ("system", "Answer using only the abstract."),
        ("human", "Abstract: Nine people took part.\nQuestion: How many joined?"),
    ]]
    chain = build(learner, model)
    try:
        result = chain.invoke(request)
    except Exception as error:
        error.add_note(f"Exercise 010 · Step 3 · build_chain() · invoking with {request!r}")
        raise
    if received != expected or result != "Nine participants.":
        observed_reply = repr(result) if isinstance(result, str) else type(result).__name__
        fail(
            3, "build_chain()", repr(request),
            f"one model call with {expected[0]!r} and the text 'Nine participants.'",
            f"model calls {received!r} and result {observed_reply}",
            "The model needs the cleaned prompt and the caller needs plain reply text.",
            "the order of the validator, prompt, supplied model, and parser",
        )


@pytest.mark.parametrize(
    ("field", "value", "missing"),
    [
        ("abstract", None, True),
        ("question", None, True),
        ("abstract", "", False),
        ("question", " \t", False),
        ("abstract", 12, False),
        ("question", None, False),
    ],
    ids=["missing-abstract", "missing-question", "empty-abstract", "blank-question",
         "numeric-abstract", "null-question"],
)
def test_invalid_request_stops_before_model(learner, field, value, missing):
    calls = []

    def model(prompt_value):
        calls.append(prompt_value)
        return AIMessage(content="A model reply.")

    request = VALID.copy()
    if missing:
        del request[field]
    else:
        request[field] = value

    chain = build(learner, model)
    case = f"input {request!r}"
    try:
        chain.invoke(request)
    except ValueError as error:
        if field in str(error).lower() and not calls:
            return
        observed = f"ValueError {str(error)!r}"
    except (AttributeError, KeyError, TypeError) as error:
        observed = f"{type(error).__name__} {str(error)!r}"
    else:
        observed = "no exception"

    fail(
        "2–3", "validate_request() in build_chain()", case,
        f"ValueError naming {field!r} and zero model calls",
        f"{observed} with a model call count of {len(calls)}",
        "A rejected request should tell the researcher what to fix before inference.",
        "the text check in Step 2 and its position in Step 3",
    )


def test_local_model_echoes_the_current_human_message(learner):
    preview = definition(learner, "preview_reply", 4)
    human_text = "Abstract: Follow-up lasted a month.\nQuestion: How long?"
    prompt = ChatPromptValue(messages=[
        SystemMessage(content="Read the supplied paper."),
        HumanMessage(content=human_text),
    ])
    result = preview(prompt)
    expected = f"Model received:\n{human_text}"
    if not isinstance(result, AIMessage) or result.content != expected:
        observed = result.content if isinstance(result, AIMessage) else type(result).__name__
        fail(
            4, "preview_reply()", repr(human_text), f"AIMessage with {expected!r}",
            repr(observed), "The echo shows the current human message and feeds the parser.",
            "which message to read and what to put in AIMessage",
        )


def test_main_builds_one_chain_and_uses_it_for_both_inputs(learner, monkeypatch, capsys):
    main = definition(learner, "main", 5)
    definition(learner, "build_chain", 3)
    builds = []
    questions = []

    def invoke(request):
        questions.append(request["question"])
        if request["question"].strip():
            return "A reply from the chain."
        raise ValueError("question must be non-blank text.")

    def build_chain(model):
        builds.append(model)
        return RunnableLambda(invoke)

    monkeypatch.setattr(learner, "build_chain", build_chain)
    try:
        main()
    except (AttributeError, KeyError, NameError, TypeError, ValueError) as error:
        fail(
            5, "main()", "running the sample requests with a test chain",
            "a printed reply and a handled ValueError", f"{type(error).__name__}: {error}",
            "Both cases need to go through the same chain.",
            "the build_chain and invoke calls and the except block",
        )
    output = capsys.readouterr().out.strip()
    expected = "A reply from the chain.\nRejected: question must be non-blank text."
    if len(builds) != 1 or questions != ["  How many people joined?  ", "  "] or output != expected:
        fail(
            5, "main()", "running the valid and blank sample questions",
            f"one build, two invocations, and {expected!r}",
            f"{len(builds)} builds, questions {questions!r}, output {output!r}",
            "The demo should show what the sequence does for each request.",
            "that you build once and print the outcome from each invocation",
        )


def test_script_prints_preview_and_rejection(learner, capsys):
    definition(learner, "main", 5)
    try:
        runpy.run_path(str(SCRIPT), run_name="__main__")
    except Exception as error:
        error.add_note("Exercise 010 · Step 5 · main() · running solution.py as a script")
        raise
    output = capsys.readouterr().out.strip()
    expected = (
        "Model received:\n"
        "Abstract: The study enrolled 24 volunteers.\n"
        "Question: How many people joined?\n"
        "Rejected: question must be non-blank text."
    )
    if output != expected:
        fail(
            5, "main()", "running solution.py", repr(expected), repr(output),
            "The script needs to show what reached the model and what was rejected.",
            "the script guard, the two sample requests, and the printed results",
        )
