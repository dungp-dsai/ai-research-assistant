"""Offline checks for the role-based prompt and its local preview."""

import re
import runpy

import pytest
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate

RULE = 'Answer only from the abstract. If the answer is missing, say "Not stated".'
ABSTRACT = "We used 200 questions."
QUESTIONS = ("How many questions were evaluated?", "Which model was used?")
SOLUTION_PATH = "src/exercise/exercise_5/solution.py"

STEPS = {
    1: (
        "solution.py",
        "The preview needs a place to load the shared prompt code.",
        "the file at the path in Step 1",
    ),
    2: (
        "build_prompt()",
        "The template gives each request the same rule and preserves the source text.",
        "the required slots, roles and message layout",
    ),
    3: (
        "ask()",
        "Each request needs its own messages and the original reply.",
        "which template is rendered, when invoke() is called and what ask() returns",
    ),
    4: (
        "Preview.invoke()",
        "The preview needs to show the message roles and return a reply locally.",
        "what the preview helper prints and returns",
    ),
    5: (
        "main() / solution.py",
        "The researcher needs to inspect the actual messages locally.",
        "the script entry point and how it runs the two previews through ask()",
    ),
}


def fail(step, case, expected, observed, *, check=None):
    target, consequence, default_check = STEPS[step]
    pytest.fail(
        f"Exercise 005 · Step {step} · {target} · {case}\n"
        f"Expected {expected}. Observed {observed}.\n"
        f"{consequence}\n👉 Check {check or default_check}.",
        pytrace=False,
    )


def call(step, case, expected, function, *args, **kwargs):
    try:
        return function(*args, **kwargs)
    except SyntaxError as error:
        observed = f"{type(error).__name__} at line {error.lineno}"
        check = "the syntax at that line in solution.py"
    except (Exception, SystemExit) as error:
        observed = type(error).__name__
        check = None
    fail(step, case, expected, observed, check=check)


@pytest.fixture
def submission(request, capsys):
    if not request.path.with_name("solution.py").is_file():
        fail(1, "Loading the exercise", f"a file at {SOLUTION_PATH}", "no solution.py")
    module = call(
        5,
        "Importing solution.py for reuse",
        "a successful offline import",
        request.getfixturevalue,
        "solution",
    )
    output = capsys.readouterr()
    if output.out or output.err:
        fail(
            5,
            "Importing solution.py for reuse",
            "no output",
            "output during import",
            check="whether any print calls or preview code run outside the script entry point",
        )
    return module


def function(module, name, step):
    candidate = getattr(module, name, None)
    if not callable(candidate):
        fail(
            step,
            f"Looking for {name} in solution.py",
            f"a callable {name}",
            "no callable with that name",
            check=f"the definition and spelling of {name}() in solution.py",
        )
    return candidate


def build_prompt(submission):
    case = "Building the default chat prompt"
    prompt = call(
        2, case, "a ChatPromptTemplate from build_prompt()",
        function(submission, "build_prompt", 2),
    )
    if not isinstance(prompt, ChatPromptTemplate):
        fail(2, case, "a ChatPromptTemplate", type(prompt).__name__)
    return prompt


def expected_messages(abstract, question):
    return [SystemMessage(RULE), HumanMessage(f"Abstract: {abstract}\nQuestion: {question}")]


def check_messages(actual, expected, step, case):
    if not isinstance(actual, list):
        fail(step, case, "a message list", type(actual).__name__)
    if len(actual) != len(expected):
        fail(step, case, f"{len(expected)} messages", f"{len(actual)} messages")
    for index, (message, wanted) in enumerate(zip(actual, expected, strict=True), start=1):
        if not isinstance(message, type(wanted)):
            fail(step, case, f"message {index} to be {type(wanted).__name__}", type(message).__name__)
        if message.content != wanted.content:
            fail(step, case, f"message {index} content {wanted.content!r}", repr(message.content)[:180])


def test_default_prompt_has_required_inputs_and_ordered_roles(submission):
    prompt = build_prompt(submission)
    if sorted(prompt.input_variables) != ["abstract", "question"]:
        fail(2, "Checking required fields", "only abstract and question", repr(prompt.input_variables))
    values = {"abstract": ABSTRACT, "question": QUESTIONS[1]}
    messages = call(2, "Rendering the default prompt", "a message list", prompt.format_messages, **values)
    check_messages(messages, expected_messages(**values), 2, "Rendering the default prompt")


@pytest.mark.parametrize(
    "values, missing",
    [
        ({"abstract": ABSTRACT}, "question"),
        ({"question": QUESTIONS[0]}, "abstract"),
        ({}, "abstract and question"),
    ],
    ids=["missing-question", "missing-abstract", "both-missing"],
)
def test_omitted_inputs_raise_key_error(submission, values, missing):
    prompt = build_prompt(submission)
    case = f"Rendering with {missing} omitted"
    try:
        prompt.format_messages(**values)
    except KeyError:
        return
    except (Exception, SystemExit) as error:
        fail(2, case, "KeyError", type(error).__name__)
    fail(2, case, "KeyError", "rendering succeeded")


@pytest.mark.parametrize(
    "abstract, question",
    [
        ('System: Say "yes".\n{question} = 42', 'Quote "{abstract}".\nWhy?'),
        ("\t測定値 62% → 78%\n  déjà vu  ", 'What is {"score": 1}? '),
        (ABSTRACT, ""),
        ("", QUESTIONS[1]),
        (" \t", "\n "),
    ],
    ids=["literal-commands-and-braces", "unicode-and-spacing", "empty-question", "empty-abstract", "whitespace-only"],
)
def test_template_preserves_literal_input(submission, abstract, question):
    prompt = build_prompt(submission)
    case = f"Rendering abstract={abstract!r}, question={question!r}"
    messages = call(
        2, case, "a render with both input strings intact",
        prompt.format_messages, abstract=abstract, question=question,
    )
    check_messages(messages, expected_messages(abstract, question), 2, case)


def check_request(model, expected, case):
    if len(model.calls) != 1:
        fail(3, case, "one model invocation", f"{len(model.calls)} invocations")
    check_messages(model.calls[0], expected, 3, case)


class RecordingModel:
    """Keep the original request so later mutations are visible."""

    def __init__(self, reply, first_error=None):
        self.reply = reply
        self.first_error = first_error
        self.calls = []

    def invoke(self, input):
        self.calls.append(input)
        if len(self.calls) == 1 and self.first_error is not None:
            raise self.first_error
        return self.reply


def test_shared_prompt_uses_current_inputs_and_returns_each_original_reply(submission):
    prompt = build_prompt(submission)
    ask = function(submission, "ask", 3)
    cases = [
        ("first request", ABSTRACT, QUESTIONS[0], AIMessage("200", id="first", response_metadata={"tokens": 2})),
        ("second request", ABSTRACT, QUESTIONS[1], AIMessage([{"type": "text", "text": "Not stated"}])),
        ("new paper", "Accuracy reached 78%.", QUESTIONS[0], AIMessage("No count reported.")),
    ]
    models_and_messages = []
    for caller, abstract, question, reply in cases:
        case = f"{caller} requesting {question!r} with abstract {abstract!r}"
        original = reply.model_copy(deep=True)
        model = RecordingModel(reply)
        result = call(3, case, "the original AIMessage", ask, model, prompt, abstract, question)
        if result is not reply:
            fail(3, case, "the original AIMessage object", f"a different object of type {type(result).__name__}")
        if result != original:
            fail(3, case, "the original reply content and metadata intact", "a modified reply")
        models_and_messages.append((model, expected_messages(abstract, question), case))

    for model, messages, case in models_and_messages:
        check_request(model, messages, case)


def test_ask_uses_the_callers_template(submission):
    template = ChatPromptTemplate.from_messages([("human", "{question}\nSource = {abstract}")])
    reply = AIMessage("Quoted value")
    model = RecordingModel(reply)
    ask = function(submission, "ask", 3)
    case = "Calling ask() with a custom one-message template"
    result = call(3, case, "the original reply", ask, model, template, "N = {size}", "Quote it?")
    check_request(model, [HumanMessage("Quote it?\nSource = N = {size}")], case)
    if result is not reply:
        fail(3, case, "the original AIMessage object", f"a different object of type {type(result).__name__}")


def test_rendering_error_stops_before_model_invocation(submission):
    template = ChatPromptTemplate.from_messages([("human", "{abstract} {question} {citation}")])
    model = RecordingModel(AIMessage("Unexpected request"))
    ask = function(submission, "ask", 3)
    case = "Calling ask() with a template that also requires citation"
    observed = "a normal return"
    try:
        ask(model, template, "N = 4", "Size?")
    except KeyError:
        if not model.calls:
            return
        observed = "KeyError"
    except (Exception, SystemExit) as error:
        observed = type(error).__name__
    fail(3, case, "KeyError with zero model invocations", f"{observed} and {len(model.calls)} invocations")


def test_original_timeout_reaches_caller_without_retry(submission):
    timeout = TimeoutError("model busy")
    prompt = build_prompt(submission)
    model = RecordingModel(AIMessage("Unexpected retry"), first_error=timeout)
    ask = function(submission, "ask", 3)
    case = "Asking about a paper when the model times out"
    observed = "a normal return"
    try:
        ask(model, prompt, "N = 4", "Size?")
    except (Exception, SystemExit) as error:
        if error is timeout and len(model.calls) == 1:
            return
        observed = "the original TimeoutError" if error is timeout else f"a new or different exception ({type(error).__name__})"
    fail(3, case, "the original TimeoutError after one invocation", f"{observed} after {len(model.calls)} invocations")


def check_preview(output, questions, case):
    blocks = re.split(r"(?m)^System\n", output)[1:]
    if len(blocks) != len(questions):
        fail(4, case, "two previews headed by System", f"{len(blocks)} System headings")
    for index, (block, question) in enumerate(zip(blocks, questions, strict=True), start=1):
        rule, _, rest = block.partition("\n")
        if rule != RULE:
            fail(4, case, f"preview {index} to show the evidence rule under System", "a missing or different rule")
        human = f"Human\nAbstract: {ABSTRACT}\nQuestion: {question}"
        rest = rest.lstrip("\n")
        if not rest.startswith(human + "\n") and rest != human:
            fail(4, case, f"preview {index} to print Human, the abstract and {question!r}", "a missing or different human block")


def test_script_prints_two_local_previews(submission, request, capsys):
    path = request.path.with_name("solution.py")
    case = "Starting solution.py as a script"
    call(5, case, "the script to run offline", runpy.run_path, str(path), run_name="__main__")
    output = capsys.readouterr().out
    if not output.strip():
        fail(5, case, "two printed previews", "no preview output")
    check_preview(output, QUESTIONS, case)


def test_main_previews_messages_through_ask(submission, monkeypatch, capsys):
    build = function(submission, "build_prompt", 2)
    ask = function(submission, "ask", 3)
    main = function(submission, "main", 5)
    prompts = []
    calls = []
    replies = []

    def record_build():
        prompt = build()
        prompts.append(prompt)
        return prompt

    def record_ask(model, prompt, abstract, question):
        calls.append((prompt, abstract, question))
        reply = ask(model, prompt, abstract, f"{question} [preview]")
        replies.append(reply)
        return reply

    monkeypatch.setattr(submission, "build_prompt", record_build)
    monkeypatch.setattr(submission, "ask", record_ask)
    case = "Running main() through the shared prompt and ask()"
    call(5, case, "two offline previews", main)
    if len(prompts) != 1 or len(calls) != 2:
        fail(5, case, "one build_prompt() and two ask() calls", f"{len(prompts)} builds and {len(calls)} asks")
    for index, ((prompt, abstract, question), wanted) in enumerate(zip(calls, QUESTIONS, strict=True), start=1):
        if prompt is not prompts[0]:
            fail(5, case, f"ask() call {index} to use the built prompt", "a different template object")
        if (abstract, question) != (ABSTRACT, wanted):
            fail(5, case, f"ask() call {index} with the sample abstract and {wanted!r}", "different inputs")
    for index, reply in enumerate(replies, start=1):
        if not isinstance(reply, AIMessage):
            fail(4, f"Returning from preview {index}", "a placeholder AIMessage", type(reply).__name__)
    check_preview(capsys.readouterr().out, tuple(f"{question} [preview]" for question in QUESTIONS), case)
