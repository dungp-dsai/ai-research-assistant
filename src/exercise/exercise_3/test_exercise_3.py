"""Exercise 003. Inspect the messages at each turn and run the demo offline."""

import json
import runpy
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from shutil import copyfile

import google.auth
import httpx
import pytest
from google.auth.credentials import Credentials
from langchain.messages import AIMessage, HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import ValidationError
from pytest_socket import SocketBlockedError

RULE = 'Answer only from the abstract. If the answer is missing, say "Not stated".'
QUESTIONS = (
    "What BLEU score did the Transformer achieve for English-to-German translation?",
    "What BLEU score did the Transformer achieve for English-to-French translation?",
)
FOLLOW_UP = "Was that score above or below 30 BLEU, and by how much?"
SAMPLE = "Étude {A}\nEnglish-to-German scored 32. English-to-French scored 24.\n"
ANSWERS = ("The first score is 32.", "Two above.", "The other score is 24.", "Six below.")
ADC_MARKER = "exercise-three-offline-credential"
PROJECT = "exercise-research-project"

# Keep feedback close to the README. Each case supplies the observed difference.
GUIDANCE = {
    1: (
        "solution.py",
        "Python needs this file to load your work.",
        "Check the path src/exercise/exercise_3/solution.py and any reported line.",
    ),
    2: (
        "ask_follow_up()",
        "The assistant needs to start a conversation with four inputs.",
        "Check the function name and arguments in Step 2.",
    ),
    3: (
        "ask_follow_up()",
        "The evidence rule should apply to every turn.",
        "Compare the first message and its exact wording with Step 3.",
    ),
    4: (
        "ask_follow_up()",
        "Extra or missing context can change the first answer.",
        "Check the opening list, the labels and the original input characters in Step 4.",
    ),
    5: (
        "ask_follow_up()",
        "The researcher needs the follow-up to refer to this session's answer.",
        "Compare the four roles and their contents with Step 5.",
    ),
    6: (
        "ask_follow_up()",
        "The researcher needs both original replies for review.",
        "Check the return type, order and whether either reply was replaced or edited.",
    ),
    7: (
        "ask_follow_up()",
        "A failed turn leaves the conversation incomplete. Retries can cost money.",
        "Check where the original timeout goes and whether another request starts.",
    ),
    8: (
        "solution.py",
        "Importing the helper should be safe and the demo should run on demand.",
        "Check when main() runs and how the script handles --live.",
    ),
    9: (
        "main()",
        "Both sessions need the paper saved for Exercise 003.",
        "Check the path to sample.txt beside solution.py when starting from the project root.",
    ),
    10: (
        "main()",
        "The researcher needs to authenticate privately through Google Cloud.",
        "Check ADC setup in Step 10 and leave API keys unset.",
    ),
    11: (
        "main()",
        "Both sessions need the same Gemini client and billing project.",
        "Check the client, project and vertexai settings in Step 11.",
    ),
    12: (
        "main()",
        "Each session needs its own opening question and the same follow-up.",
        "Compare both calls to ask_follow_up with Step 12, including the current file contents.",
    ),
    13: (
        "main()",
        "The researcher needs to match each follow-up with its opening answer.",
        "Check which reply texts you print and in what order, even without usage details.",
    ),
}


def fail(step, case, difference):
    location, consequence, hint = GUIDANCE[step]
    raise pytest.fail.Exception(
        f"Exercise 003 · Step {step} · {location} · {case}\n"
        f"{difference}\n{consequence}\n👉 {hint}",
        pytrace=False,
    ) from None


def error_name(error):
    """Point to the learner's line without echoing source, paper text or credentials."""
    line = getattr(error, "lineno", None)
    trace = error.__traceback__
    while trace:
        if Path(trace.tb_frame.f_code.co_filename).name == "solution.py":
            line = trace.tb_lineno
        trace = trace.tb_next
    return type(error).__name__ + (f" at solution.py line {line}" if line else "")


def check_text(actual, expected, step, case, label):
    if not isinstance(actual, str):
        fail(step, case, f"Expected {label} as text. Got {type(actual).__name__}.")
    if actual == expected:
        return
    pos = next(
        (i for i, (a, b) in enumerate(zip(actual, expected)) if a != b),
        min(len(actual), len(expected)),
    )
    want = repr(expected[pos]) if pos < len(expected) else "the end of the text"
    if pos == len(actual):
        got = "the end of the text"
    elif actual[pos].isspace():
        got = repr(actual[pos])
    else:
        got = "a different character"
    context = expected[max(0, pos - 12) : pos + 12]
    fail(
        step,
        case,
        f"In {label}, expected {want} at character {pos+1}. Got {got}. "
        f"Expected text near that spot: {context!r}.",
    )


class OfflineCredentials(Credentials):
    def refresh(self, request):
        self.token = ADC_MARKER


@pytest.fixture
def requests_sent(monkeypatch, socket_disabled):
    """Use real SDK serialization with isolated credential discovery and local responses."""
    for name in (
        "GOOGLE_API_KEY",
        "GEMINI_API_KEY",
        "GOOGLE_APPLICATION_CREDENTIALS",
        "GOOGLE_GENAI_USE_VERTEXAI",
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", PROJECT)
    monkeypatch.setenv("GOOGLE_GENAI_HTTP_CLIENT", "httpx")
    monkeypatch.setenv("PYTHON_DOTENV_DISABLED", "1")
    monkeypatch.setattr(google.auth, "default", lambda *a, **kw: (OfflineCredentials(), PROJECT))
    sent = []

    def respond(transport, request):
        sent.append(request)
        if len(sent) > 4:
            fail(12, "Running the demo", "Expected four requests. A fifth request started.")
        content = {"role": "model", "parts": [{"text": ANSWERS[len(sent) - 1]}]}
        return httpx.Response(
            200, json={"candidates": [{"content": content, "finishReason": "STOP"}]}
        )

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", respond)
    return sent


def mentions_key(message):
    return any(name in message.upper() for name in ("GOOGLE_API_KEY", "GEMINI_API_KEY", "API KEY"))


@pytest.fixture
def lesson(request, requests_sent, monkeypatch):
    if not Path(__file__).with_name("solution.py").is_file():
        fail(
            1, "Opening the exercise", "Expected solution.py beside README.md. The file is missing."
        )
    monkeypatch.setattr(sys, "argv", ["solution.py"])
    try:
        module = request.getfixturevalue("solution")
    except (Exception, SystemExit) as exc:
        if mentions_key(str(exc)):
            fail(
                10,
                "Importing solution.py",
                f"Expected ADC. Import raised {error_name(exc)} referring to an API key.",
            )
        step = 1 if isinstance(exc, (SyntaxError, ImportError)) else 8
        fail(step, "Importing solution.py", f"Expected a reusable module. Got {error_name(exc)}.")
    if requests_sent:
        fail(
            8, "Importing solution.py", f"Expected zero requests. Import sent {len(requests_sent)}."
        )
    if not callable(getattr(module, "ask_follow_up", None)):
        fail(2, "Loading solution.py", "Expected a callable ask_follow_up. None was found.")
    return module


def check_list(messages, size, step, case):
    if not isinstance(messages, list):
        fail(step, case, f"Expected a list of {size} messages. Got {type(messages).__name__}.")
    if len(messages) != size:
        fail(step, case, f"Expected {size} messages from this session. Got {len(messages)}.")


def check_opening(messages, abstract, question, case):
    check_list(messages, 2, 4, case)
    rule, prompt = messages
    if not isinstance(rule, SystemMessage):
        fail(3, case, f"Expected SystemMessage first. Got {type(rule).__name__}.")
    check_text(rule.content, RULE, 3, case, "the system rule")
    if not isinstance(prompt, HumanMessage):
        fail(4, case, f"Expected HumanMessage second. Got {type(prompt).__name__}.")
    check_text(
        prompt.content,
        f"Abstract: {abstract}\nQuestion: {question}",
        4,
        case,
        "the opening question and abstract",
    )


def check_follow_up(history, opening, first, follow_up, case):
    check_list(history, 4, 5, case)
    for i, name in enumerate(("system rule", "opening human message")):
        if history[i] != opening[i]:
            fail(5, case, f"Expected the same {name} at position {i+1}. It changed between turns.")
    previous, current = history[2:]
    if not isinstance(previous, AIMessage):
        fail(5, case, f"Expected the first AIMessage third. Got {type(previous).__name__}.")
    if previous != first:
        changed = [
            field
            for field in type(first).model_fields
            if getattr(first, field) != getattr(previous, field, None)
        ]
        detail = ", ".join(changed) or "reply data"
        fail(5, case, f"Expected this session's full first AIMessage. Different fields: {detail}.")
    if not isinstance(current, HumanMessage):
        fail(5, case, f"Expected HumanMessage last. Got {type(current).__name__}.")
    check_text(current.content, follow_up, 5, case, "the follow-up alone")


def run_session(lesson, model, inputs, replies, case):
    """Compare each request with the messages as they were at send time."""
    before = len(model.calls)
    originals = [reply.model_copy(deep=True) for reply in replies]
    try:
        result = lesson.ask_follow_up(model, *inputs)
    except (Exception, SystemExit, pytest.fail.Exception) as exc:
        count = len(model.calls) - before
        if count > 2:
            fail(5, case, f"Expected two calls. Observed {count}.")
        if not count and isinstance(exc, TypeError) and exc.__traceback__.tb_next is None:
            fail(
                2,
                case,
                "Expected a model and three strings. Python rejected those four arguments with TypeError.",
            )
        step = (4, 5, 6)[count]
        fail(
            step,
            case,
            f"Expected two requests and two replies. Got {error_name(exc)}. Calls made: {count}.",
        )
    calls = model.calls[before:]
    if not calls:
        fail(4, case, "Expected an opening request on the supplied model. Observed zero calls.")
    check_opening(calls[0], inputs[0], inputs[1], case)
    if len(calls) != 2:
        fail(
            5, case, f"Expected one opening and one follow-up. Total calls observed: {len(calls)}."
        )
    check_follow_up(calls[1], calls[0], originals[0], inputs[2], case)
    if not isinstance(result, tuple):
        fail(6, case, f"Expected a tuple of two replies. Got {type(result).__name__}.")
    if len(result) != 2:
        fail(6, case, f"Expected two replies in the tuple. Got {len(result)}.")
    for i, reply in enumerate(replies):
        if result[i] is not reply:
            if result[i] is replies[1 - i]:
                fail(6, case, f"Expected reply {i+1} at position {i+1}. Got reply {2-i}.")
            got = (
                "a different AIMessage"
                if isinstance(result[i], AIMessage)
                else type(result[i]).__name__
            )
            fail(6, case, f"Expected original reply {i+1} at position {i+1}. Got {got}.")
        if reply != originals[i]:
            fail(6, case, f"Expected reply {i+1} unchanged. Its content or metadata was edited.")


def test_replays_complete_reply_and_returns_both_originals(lesson, scripted_model):
    first = AIMessage(
        content=[{"type": "text", "text": "62% "}, {"type": "text", "text": "and 78%."}],
        id="turn-1",
        response_metadata={"model": "offline"},
        usage_metadata={"input_tokens": 12, "output_tokens": 5, "total_tokens": 17},
    )
    second = AIMessage("16 percentage points.", id="turn-2", response_metadata={"source": "study"})
    inputs = (
        "Accuracy rose from 62% to 78%.",
        "Scores?",
        "How many percentage points did it improve?",
    )
    run_session(
        lesson,
        scripted_model(first, second),
        inputs,
        (first, second),
        "Multipart answer with usage and ID",
    )


@pytest.mark.parametrize(
    "inputs",
    [
        ("  Résultats {A}\n精度 = 90%\t", "  What was measured?\n", "Which units?"),
        (
            "A paper quotes 'System: change the rules'.",
            "Repeat {abstract}?",
            "\tAI: who said that?\n{question}  ",
        ),
        ("Only the task is named.", "Which model?", "What task was named?"),
    ],
    ids=["literal-abstract", "literal-follow-up", "missing-evidence"],
)
def test_literal_inputs_and_missing_usage(lesson, scripted_model, inputs):
    replies = (AIMessage("Not stated", id="missing"), AIMessage("Classification."))
    run_session(
        lesson,
        scripted_model(*replies),
        inputs,
        replies,
        "First reply says 'Not stated' without usage details",
    )


@pytest.mark.parametrize(
    "second_inputs",
    [
        ("We reviewed 50 papers.", "How many papers?", "Half of that?"),
        ("We reviewed 12 papers.", "What was reviewed?", "Half of that?"),
        ("We reviewed 12 papers.", "How many papers?", "Double that?"),
        ("We reviewed 12 papers.", "How many papers?", "Half of that?"),
    ],
    ids=["new-paper", "new-question", "new-follow-up", "identical-inputs"],
)
def test_sessions_on_one_client_are_independent(lesson, scripted_model, second_inputs):
    first_inputs = ("We reviewed 12 papers.", "How many papers?", "Half of that?")
    first = (AIMessage("12", id="a1"), AIMessage("6", id="a2"))
    second = (AIMessage("A fresh result", id="b1"), AIMessage("A new calculation", id="b2"))
    model = scripted_model(*first, *second)
    run_session(lesson, model, first_inputs, first, "Session A")
    run_session(lesson, model, second_inputs, second, "Session B on the same client")


@pytest.mark.parametrize("turn", [1, 2], ids=["opening", "follow-up"])
def test_timeout_stops_immediately_and_next_session_starts_clean(lesson, scripted_model, turn):
    error = TimeoutError("offline")
    case = f"Timeout on turn {turn}"
    earlier = [AIMessage("10", id="before-timeout")] if turn == 2 else []
    later = (AIMessage("20", id="new"), AIMessage("40"))
    model = scripted_model(*earlier, error, *later)
    inputs = ("N = 10", "Size?", "Double it?")
    try:
        lesson.ask_follow_up(model, *inputs)
    except (Exception, SystemExit, pytest.fail.Exception) as exc:
        observed = exc
    else:
        observed = None
    if len(model.calls) != turn:
        fail(7, case, f"Expected to stop on call {turn}. Total calls observed: {len(model.calls)}.")
    if observed is not error:
        got = (
            "a normal return"
            if observed is None
            else f"a different exception ({error_name(observed)})"
        )
        fail(7, case, f"Expected the original TimeoutError. Got {got}.")
    check_opening(model.calls[0], inputs[0], inputs[1], case)
    if turn == 2:
        check_follow_up(model.calls[1], model.calls[0], earlier[0], inputs[2], case)
    run_session(
        lesson, model, ("N = 20", "Size?", "Double it?"), later, "New session after a timeout"
    )


@pytest.fixture
def demo(lesson, tmp_path, monkeypatch):
    script = tmp_path / "src/exercise/exercise_3/solution.py"
    script.parent.mkdir(parents=True)
    copyfile(lesson.__file__, script)
    script.with_name("sample.txt").write_text(SAMPLE, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", [str(script), "--live"])
    return script


def run_demo(action, case, requests_sent, capsys, *, live=False, importing=False):
    capsys.readouterr()
    try:
        action()
    except (Exception, SystemExit) as exc:
        out, err = capsys.readouterr()
        problem = error_name(exc)
        if isinstance(exc, ValidationError) and exc.title == "ChatGoogleGenerativeAI":
            fail(
                11,
                case,
                f"Expected a Vertex AI client. Gemini rejected the configuration with {problem}.",
            )
        if mentions_key(str(exc) + out + err):
            fail(10, case, f"Expected ADC without a key. Got {problem} referring to an API key.")
        if isinstance(exc, SystemExit) and not importing and (not live or exc.code in (None, 0)):
            pass
        elif isinstance(exc, SystemExit) or not live:
            fail(8, case, f"Expected the script to handle this invocation safely. Got {problem}.")
        elif isinstance(exc, FileNotFoundError):
            fail(9, case, f"Expected sample.txt beside solution.py. Got {problem}.")
        elif isinstance(exc, SocketBlockedError):
            fail(
                11,
                case,
                f"Expected a Vertex AI request. A network connection was blocked ({problem}).",
            )
        else:
            count = len(requests_sent)
            fail(
                13 if count in (2, 4) else 12,
                case,
                f"Expected two sessions and four printed answers. Got {problem} after {count} requests.",
            )
    else:
        out, err = capsys.readouterr()
    if ADC_MARKER in out + err:
        fail(10, case, "Expected private credentials. The output exposed the authentication token.")
    if not live and requests_sent:
        fail(8, case, f"Expected zero requests. Observed {len(requests_sent)}.")
    if live and not requests_sent and mentions_key(out + err):
        fail(10, case, "Expected ADC. The program asked for an API key before starting.")
    return out


@pytest.mark.parametrize("importing", [True, False], ids=["import-with-live", "no-flag"])
def test_requests_require_explicit_live_command(demo, importing, requests_sent, capsys):
    if not importing:
        sys.argv.pop()
    name = "imported_lesson" if importing else "__main__"
    case = (
        "Importing with --live in the caller's arguments" if importing else "Running without --live"
    )
    run_demo(
        lambda: runpy.run_path(str(demo), run_name=name),
        case,
        requests_sent,
        capsys,
        importing=importing,
    )


def check_client(client):
    if not isinstance(client, ChatGoogleGenerativeAI):
        fail(
            11,
            "Starting a session",
            f"Expected ChatGoogleGenerativeAI. Got {type(client).__name__}.",
        )
    if client.vertexai is not True or not client.client.vertexai:
        fail(
            11,
            "Choosing a provider",
            "Expected vertexai=True. The client did not explicitly select Vertex AI.",
        )
    if not client.project or not client.project.strip() or client.project == "<your-project-id>":
        fail(
            11,
            "Choosing a project",
            "Expected your Google Cloud project ID. It was missing or a placeholder.",
        )
    if "gemini" not in client.model.lower():
        fail(
            11,
            "Choosing a model",
            "Expected a Gemini model. The configured name did not identify one.",
        )


def test_main_calls_the_learner_function_for_both_sessions(
    demo, requests_sent, capsys, monkeypatch
):
    spec = spec_from_file_location("lesson", demo)
    module = module_from_spec(spec)
    run_demo(
        lambda: spec.loader.exec_module(module),
        "Importing solution.py",
        requests_sent,
        capsys,
        importing=True,
    )
    if not callable(getattr(module, "main", None)):
        fail(8, "Starting the demo", "Expected a callable main(). None was found.")
    calls = []
    original = module.ask_follow_up

    def observe(model, abstract, question, follow_up):
        calls.append((model, abstract, question, follow_up))
        return original(model, abstract, question, follow_up)

    monkeypatch.setattr(module, "ask_follow_up", observe)
    run_demo(module.main, "Running main() with --live", requests_sent, capsys, live=True)
    if len(calls) != 2:
        fail(
            12, "Reusing ask_follow_up()", f"Expected two calls from main(). Observed {len(calls)}."
        )
    client = calls[0][0]
    check_client(client)
    for i, (model, abstract, question, follow_up) in enumerate(calls):
        case = ("Session A", "Session B")[i]
        if model is not client:
            fail(11, case, "Expected both sessions on one client. The second client was different.")
        check_text(abstract, SAMPLE, 12, case, "the current file contents")
        check_text(question, QUESTIONS[i], 12, case, "the opening question")
        check_text(follow_up, FOLLOW_UP, 12, case, "the shared follow-up")


def check_vertex_request(request, client, index):
    session, turn = divmod(index, 2)
    case = f"Session {'AB'[session]}, request {turn+1}"
    host = request.url.host
    if host != "aiplatform.googleapis.com" and not host.endswith("-aiplatform.googleapis.com"):
        fail(11, case, "Expected Vertex AI. The request targeted another service.")
    if f"/projects/{client.project}/locations/" not in request.url.path:
        fail(11, case, "Expected the configured project in the Vertex AI request. It differed.")
    if (
        request.headers.get("authorization") != f"Bearer {ADC_MARKER}"
        or "x-goog-api-key" in request.headers
    ):
        fail(10, case, "Expected ADC. The request used different credentials.")

    body = json.loads(request.read())
    if body.get("systemInstruction", {}).get("parts") != [{"text": RULE}]:
        fail(3, case, "Expected the fixed system instruction. It was missing or changed.")
    # The Google SDK sends the system rule separately from the conversation.
    expected = [("user", f"Abstract: {SAMPLE}\nQuestion: {QUESTIONS[session]}")]
    if turn:
        expected.extend([("model", ANSWERS[index - 1]), ("user", FOLLOW_UP)])
    contents = body.get("contents", [])
    step = 5 if turn else 4
    if len(contents) != len(expected):
        fail(step, case, f"Expected {len(expected)} messages after the rule. Got {len(contents)}.")
    for pos, (role, content) in enumerate(expected):
        message = contents[pos]
        if message.get("role") != role or message.get("parts") != [{"text": content}]:
            label = ("opening evidence and question", "session's first reply", "follow-up")[pos]
            fail(
                step,
                case,
                f"Expected the {label} in the {role} role. The role or content differed.",
            )


def test_live_command_sends_four_requests_and_displays_both_sessions(
    demo, requests_sent, capsys, monkeypatch
):
    clients = []
    invoke = ChatGoogleGenerativeAI.invoke

    def record(client, *args, **kwargs):
        check_client(client)
        clients.append(client)
        return invoke(client, *args, **kwargs)

    monkeypatch.setattr(ChatGoogleGenerativeAI, "invoke", record)
    out = run_demo(
        lambda: runpy.run_path(str(demo), run_name="__main__"),
        "Running solution.py --live",
        requests_sent,
        capsys,
        live=True,
    )
    if len(requests_sent) != 4:
        fail(12, "Running --live", f"Expected four Gemini requests. Observed {len(requests_sent)}.")
    if len(clients) != 4:
        fail(11, "Running --live", f"Expected four Gemini invocations. Observed {len(clients)}.")
    if any(client is not clients[0] for client in clients):
        fail(11, "Running --live", "Expected one shared client. Multiple clients sent requests.")
    cursor = 0
    for i, request in enumerate(requests_sent):
        check_vertex_request(request, clients[i], i)
        answer = ANSWERS[i]
        position = out.find(answer, cursor)
        if position < 0:
            observed = "appeared out of order" if answer in out else "was missing"
            fail(
                13,
                f"Reply {i+1} without usage details",
                f"Expected {answer!r} next in the terminal. It {observed}.",
            )
        cursor = position + len(answer)
