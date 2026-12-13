import json
import runpy
import shutil
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import google.auth
import httpx
import pytest
from google.auth.credentials import Credentials
from langchain_core.messages import AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import ValidationError
from pytest_socket import SocketBlockedError

QUESTIONS = (
    "How many GPUs did the team use for English-to-French training?",
    "Which GPU model did the team use for English-to-French training?",
)
TEST_PROJECT = "exercise-research-project"
ADC_MARKER = "offline-vertex-credential"
SAMPLE = "English-to-French training used 12 GPUs.\nStudy {A}."
ANSWERS = ("A dozen devices.", "No hardware name given.")


def fail(step, case, difference, consequence, hint):
    location = "solution.py" if step == 1 else "ask()" if step <= 7 else "main()"
    # Never display the original exception text, which can include keys or paper text.
    raise pytest.fail.Exception(
        f"Exercise 001 · Step {step} · {location} · {case}\n"
        f"{difference}\n{consequence}\n👉 {hint}",
        pytrace=False,
    ) from None


def error_name(error):
    """Locate a learner error without printing source, credentials or input data."""
    trace = error.__traceback__
    line = getattr(error, "lineno", None)
    while trace:
        if Path(trace.tb_frame.f_code.co_filename).name == "solution.py":
            line = trace.tb_lineno
        trace = trace.tb_next
    location = f" at solution.py line {line}" if line else ""
    return type(error).__name__ + location


class OfflineCredentials(Credentials):
    """Exercise the SDK's normal refresh path without a Google login."""

    def refresh(self, request):
        self.token = ADC_MARKER


@pytest.fixture
def lesson(request, monkeypatch, socket_disabled):
    """Set up the offline environment before the shared fixture imports learner code."""
    for name in (
        "GOOGLE_API_KEY",
        "GEMINI_API_KEY",
        "GOOGLE_APPLICATION_CREDENTIALS",
        "GOOGLE_GENAI_USE_VERTEXAI",
    ):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("GOOGLE_CLOUD_PROJECT", TEST_PROJECT)
    monkeypatch.setattr(
        google.auth, "default", lambda *args, **kwargs: (OfflineCredentials(), TEST_PROJECT)
    )
    monkeypatch.setenv("PYTHON_DOTENV_DISABLED", "1")
    monkeypatch.setenv("GOOGLE_GENAI_HTTP_CLIENT", "httpx")
    if not Path(__file__).with_name("solution.py").is_file():
        fail(
            1,
            "Opening the exercise",
            "Expected solution.py next to the README. The file is missing.",
            "Python needs the file to load your functions.",
            "Check the path src/exercise/exercise_1/solution.py.",
        )
    try:
        module = request.getfixturevalue("solution")
    except (Exception, SystemExit) as exc:
        fail(
            1,
            "Importing your file",
            f"Expected the module to load. Import raised {error_name(exc)}.",
            "The assistant cannot use ask() until the file loads.",
            "Check the reported line, imports and any code that runs at startup.",
        )
    if not callable(getattr(module, "ask", None)):
        fail(
            2,
            "Finding the question function",
            "Expected a callable named ask. Python couldn't find one in solution.py.",
            "The assistant needs a reusable function to ask about another paper.",
            "Check the spelling and indentation of ask(model, abstract_path, question).",
        )
    return module


def check_prompt(prompt, abstract, question, case, *, demo=False):
    if not isinstance(prompt, str):
        fail(
            5,
            case,
            f"Expected one plain string. Received {type(prompt).__name__}.",
            "The model needs the paper and question together in a single prompt.",
            "Check the value you pass to model.invoke.",
        )
    for field, value in [("abstract", abstract), ("question", question)]:
        count = prompt.count(value)
        if count != 1:
            step = 5
            hint = f"Check whether you changed, omitted or repeated the {field}, including spaces and line breaks."
            if demo:
                step = 9 if field == "abstract" else 12
                hint = (
                    "Check that both questions use the current sample.txt beside solution.py."
                    if field == "abstract"
                    else "Compare the question text and order with Step 12."
                )
            fail(
                step,
                case,
                f"Expected the current {field} exactly once, unchanged. Found {count} exact matches.",
                "Changing the evidence or question can change the answer.",
                hint,
            )


def check_answer(lesson, model, path, question, expected, case):
    """Check the request and the shape of the reply before inspecting its contents."""
    before = len(model.calls)
    abstract = path.read_text(encoding="utf-8")
    original = expected.model_copy(deep=True)
    try:
        result = lesson.ask(model, path, question)
    except pytest.fail.Exception:
        fail(
            5,
            case,
            f"Expected one model call. Observed {len(model.calls) - before}.",
            "Extra requests may charge the researcher twice.",
            "Check how often ask() invokes the model for one question.",
        )
    except (Exception, SystemExit) as exc:
        if len(model.calls) > before:
            fail(
                7,
                case,
                f"Expected (reply, text) after the model answered. Got {error_name(exc)}.",
                "The researcher cannot read this reply.",
                "Check how you handle replies containing plain text or multiple pieces.",
            )
        if isinstance(exc, (OSError, UnicodeError)):
            fail(
                3,
                case,
                f"Expected to read a valid UTF-8 file. Got {error_name(exc)}.",
                "The model needs the current paper as evidence.",
                "Check the path and encoding used to read the abstract.",
            )
        fail(
            2,
            case,
            f"Expected ask(model, abstract_path, question) to accept valid inputs. Got {error_name(exc)} before a model call.",
            "The question never reached the supplied model.",
            "Check the function arguments and what runs before model.invoke.",
        )
    calls = model.calls[before:]
    if len(calls) != 1:
        fail(
            5,
            case,
            f"Expected one call to the supplied model. Observed {len(calls)}.",
            "Each question needs one fresh answer from the selected model.",
            "Check which model ask() uses and when it returns.",
        )
    check_prompt(calls[0], abstract, question, case)
    if not isinstance(result, tuple) or len(result) != 2:
        shape = (
            f"a tuple of length {len(result)}"
            if isinstance(result, tuple)
            else type(result).__name__
        )
        fail(
            7,
            case,
            f"Expected a two-item tuple (reply, text). Received {shape}.",
            "The caller needs both the full message and the readable answer.",
            "Check what ask() returns after the model replies.",
        )
    reply, text = result
    if reply is not expected or reply != original:
        problem = "a different object" if reply is not expected else "a modified message"
        fail(
            7,
            case,
            f"Expected the original unchanged AIMessage first. Received {problem}.",
            "Rebuilding or changing the reply can lose usage details.",
            "Check which object you keep from the model call.",
        )
    if text != original.text:
        observed = f"{len(text)} characters" if isinstance(text, str) else type(text).__name__
        fail(
            7,
            case,
            f"Expected the visible text {str(original.text)!r}. Got different output ({observed}).",
            "The screen may show incomplete text or extra data.",
            "Check how AIMessage exposes visible text across all content blocks.",
        )
    return calls[0]


def test_same_question_after_replacing_the_paper(lesson, scripted_model, tmp_path):
    path = tmp_path / "paper.txt"
    question = "How many questions did this study use?"
    first = "We evaluated retrieval on 200 questions."
    second = "The second study used 48 questions."
    replies = [AIMessage("200 questions.", id="r1"), AIMessage("48 questions.", id="r2")]
    model = scripted_model(*replies)
    path.write_text(first, encoding="utf-8")
    check_answer(lesson, model, path, question, replies[0], "First paper")
    path.write_text(second, encoding="utf-8")
    prompt = check_answer(
        lesson, model, path, question, replies[1], "Paper replaced at the same path"
    )
    if first in prompt or replies[0].content in prompt:
        fail(
            3,
            "Paper replaced at the same path",
            "Expected only the second study. The request still includes the first study or its answer.",
            "The assistant could report 200 questions for a study that used 48.",
            "Check where you read the file and whether you keep earlier results.",
        )


def test_keeps_unicode_braces_and_whitespace(lesson, scripted_model, tmp_path):
    path = tmp_path / "résumé.txt"
    path.write_text(" Étude de {retrieval}\n言語: 日本語\n", encoding="utf-8")
    reply = AIMessage("日本語")
    check_answer(
        lesson,
        scripted_model(reply),
        path,
        "  Quelle langue a été étudiée ?  ",
        reply,
        "Unicode, braces and surrounding spaces",
    )


def test_second_question_uses_the_same_source_but_no_previous_turn(
    lesson, scripted_model, tmp_path
):
    path = tmp_path / "study.txt"
    path.write_text("The 200 questions all concerned Python.", encoding="utf-8")
    first, second = AIMessage("Two hundred."), AIMessage("Python only.")
    model = scripted_model(first, second)
    check_answer(lesson, model, path, "Sample size?", first, "First question")
    prompt = check_answer(
        lesson, model, path, "What was the limitation?", second, "New question on the same paper"
    )
    if "Sample size?" in prompt or first.content in prompt:
        fail(
            5,
            "New question on the same paper",
            "Expected only the new question and abstract. Found a previous turn.",
            "The first answer could influence the second one.",
            "Check which values go into each new request.",
        )


def test_uses_the_supplied_model_even_for_identical_inputs(lesson, scripted_model, tmp_path):
    path = tmp_path / "paper.txt"
    path.write_text("We used 12 examples.", encoding="utf-8")
    for reply in [AIMessage("12"), AIMessage("Twelve examples.")]:
        check_answer(
            lesson,
            scripted_model(reply),
            path,
            "Sample size?",
            reply,
            "Same inputs with a different model",
        )


def test_preserves_metadata_and_all_visible_blocks(lesson, scripted_model, tmp_path):
    path = tmp_path / "résumé.txt"
    path.write_text("The accuracy changed.", encoding="utf-8")
    reply = AIMessage(
        content=[
            {"type": "text", "text": "62% → "},
            {"type": "image", "url": "https://example.invalid/chart.png"},
            {"type": "text", "text": "78%."},
        ],
        id="run-19",
        response_metadata={"model": "local", "tokens": 17},
    )
    check_answer(
        lesson, scripted_model(reply), path, "What changed?", reply, "Two text blocks and an image"
    )


@pytest.mark.parametrize(
    "source, question",
    [("", "Scope?"), (" \n\t", "Limitations?"), ("Only Python.", ""), ("Only Python.", " \t")],
    ids=["empty-file", "whitespace-file", "empty-question", "whitespace-question"],
)
def test_no_model_cost_for_blank_inputs(lesson, scripted_model, tmp_path, source, question):
    path = tmp_path / "abstract.txt"
    path.write_text(source, encoding="utf-8")
    field, value = ("abstract", source) if not source.strip() else ("question", question)
    check_rejection(
        lesson,
        scripted_model(),
        path,
        question,
        4,
        f"Blank {field} {value!r}",
        ValueError,
        f"Check how you decide whether the {field} contains any readable text.",
    )


def test_missing_source_never_reaches_model(lesson, scripted_model, tmp_path):
    check_rejection(
        lesson,
        scripted_model(),
        tmp_path / "missing.txt",
        "How many trials?",
        3,
        "Missing abstract file",
        FileNotFoundError,
        "Check what happens when the file cannot be opened.",
    )


def check_rejection(lesson, model, path, question, step, case, expected, hint):
    try:
        lesson.ask(model, path, question)
    except (Exception, SystemExit, pytest.fail.Exception) as exc:
        if isinstance(exc, expected) and not model.calls:
            return
        observed = error_name(exc)
    else:
        observed = "a normal return"
    if model.calls:
        observed = "one model call" if len(model.calls) == 1 else f"{len(model.calls)} model calls"
    fail(
        step,
        case,
        f"Expected {expected.__name__} before any model call. Observed {observed}.",
        "The researcher could pay for a request that cannot answer the question.",
        hint,
    )


def test_timeout_is_visible_to_caller(lesson, scripted_model, tmp_path):
    path = tmp_path / "paper.txt"
    path.write_text("Small sample.", encoding="utf-8")
    error = TimeoutError("model unavailable")
    model = scripted_model(error)
    try:
        lesson.ask(model, path, "Sample size?")
    except (Exception, SystemExit, pytest.fail.Exception) as exc:
        if exc is error and len(model.calls) == 1:
            return
        observed = "a new TimeoutError" if isinstance(exc, TimeoutError) else error_name(exc)
    else:
        observed = "a normal return"
    if len(model.calls) != 1:
        observed = f"{len(model.calls)} calls"
    fail(
        6,
        "Model timed out",
        f"Expected the original TimeoutError after one call. Got {observed}.",
        "The caller needs to know the request failed. Retrying could cost money.",
        "Check whether ask() replaces the error, hides it or makes another call.",
    )


@pytest.fixture
def demo_script(lesson, tmp_path, monkeypatch):
    """Run the demo on a second study, independently of the learner's sample."""
    folder = tmp_path / "src/exercise/exercise_1"
    folder.mkdir(parents=True)
    script = folder / "solution.py"
    shutil.copyfile(lesson.__file__, script)
    (folder / "sample.txt").write_text(SAMPLE, encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", [str(script), "--live"])
    if not callable(getattr(lesson, "main", None)):
        fail(
            8,
            "Finding the demo",
            "Expected a callable main(). Python couldn't find one.",
            "The researcher needs a way to run the example deliberately.",
            "Check the name and indentation of main() in solution.py.",
        )
    return script


def credential_failure(observed):
    fail(
        10,
        "Using Application Default Credentials",
        f"Expected the demo to use ADC with no API key set. {observed}",
        "A researcher who already signed in to Google Cloud should be able to run the demo.",
        "Check whether main() requires a separate key before it can use your Google Cloud login.",
    )


def auth_failure(observed):
    fail(
        11,
        "Connecting to Gemini",
        f"Expected Vertex AI with your Google Cloud project. {observed}",
        "Both questions need to run through the intended project.",
        "Check the project and vertexai settings on your ChatGoogleGenerativeAI client.",
    )


def output_failure(difference):
    fail(
        12,
        "Displaying the two replies",
        difference,
        "The researcher needs both answers and the available usage totals.",
        "Check which parts of each reply you keep and print, including when usage is missing.",
    )


@pytest.fixture
def token_counts():
    return [431, 527]


@pytest.fixture
def gemini_prompts(monkeypatch, token_counts):
    """Keep LangChain and Google's request building, and intercept HTTP locally."""
    prompts = []
    project = None
    invoke = ChatGoogleGenerativeAI.invoke

    def verify_backend(model, *args, **kwargs):
        nonlocal project
        if model.vertexai is not True or not model.client.vertexai:
            auth_failure("The client did not explicitly select Vertex AI.")
        if not model.project or not model.project.strip() or model.project == "<your-project-id>":
            auth_failure("The client is missing a project ID.")
        project = model.project
        return invoke(model, *args, **kwargs)

    def respond(transport, request):
        host = request.url.host
        if host != "aiplatform.googleapis.com" and not host.endswith("-aiplatform.googleapis.com"):
            auth_failure("The client contacted a different endpoint.")
        if not project or f"/projects/{project}/locations/" not in request.url.path:
            auth_failure("The request did not target the configured project.")
        if (
            request.headers.get("authorization") != f"Bearer {ADC_MARKER}"
            or "x-goog-api-key" in request.headers
        ):
            credential_failure("The request used different credentials.")
        index = len(prompts)
        if index >= 2:
            fail(
                12,
                "Running the demo",
                "Expected two Gemini calls. A third request started.",
                "Extra requests may cost money.",
                "Check how often main() calls ask().",
            )
        contents = json.loads(request.read()).get("contents", [])
        if len(contents) != 1:
            fail(
                5,
                f"Demo question {index + 1}",
                f"Expected one message. Gemini received {len(contents)} messages.",
                "Previous turns could influence the new answer.",
                "Check how you build a fresh prompt for each question.",
            )
        parts = contents[0].get("parts", [])
        if len(parts) != 1 or "text" not in parts[0]:
            fail(
                5,
                f"Demo question {index + 1}",
                "Expected one text part. The request had a different format.",
                "Gemini needs the full question and paper together.",
                "Check what you pass to model.invoke.",
            )
        prompts.append(parts[0]["text"])
        content = {"role": "model", "parts": [{"text": ANSWERS[index]}]}
        body = {"candidates": [{"content": content, "finishReason": "STOP"}]}
        total = token_counts[index]
        if total is not None:
            body["usageMetadata"] = {
                "promptTokenCount": total - 5,
                "candidatesTokenCount": 5,
                "totalTokenCount": total,
            }
        return httpx.Response(200, json=body)

    monkeypatch.setattr(ChatGoogleGenerativeAI, "invoke", verify_backend)
    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", respond)
    return prompts


def requires_key(message):
    return any(name in message.upper() for name in ("GOOGLE_API_KEY", "GEMINI_API_KEY", "API KEY"))


def run_script(script, capsys, *, importing=False, missing_usage=False):
    name = "imported_lesson" if importing else "__main__"
    try:
        runpy.run_path(str(script), run_name=name)
    except SystemExit as exc:
        if importing:
            fail(
                8,
                "Importing solution.py",
                "Expected a quiet import. The program exited.",
                "Other programs need to reuse ask() safely.",
                "Check what executes when Python imports the file.",
            )
        if exc.code not in (None, 0) and "--live" in sys.argv:
            out, err = capsys.readouterr()
            if requires_key(out + err + str(exc.code)):
                credential_failure("The program stopped to ask for an API key.")
            fail(
                8,
                "Starting the demo",
                "Expected a normal run. The program exited early.",
                "The researcher cannot reach the demo.",
                "Check how main() handles --live and imports.",
            )
    except Exception as exc:
        error = error_name(exc)
        if importing:
            fail(
                8,
                "Importing with --live in the caller's arguments",
                f"Expected a quiet import. Got {error}.",
                "Other programs need to reuse ask() safely.",
                "Check what executes when Python imports the file.",
            )
        if isinstance(exc, ValidationError) and exc.title == "ChatGoogleGenerativeAI":
            auth_failure(f"The Gemini client rejected its configuration with {error}.")
        if requires_key(str(exc)):
            credential_failure(f"The program raised {error} referring to an API key.")
        if isinstance(exc, FileNotFoundError):
            fail(
                9,
                "Locating sample.txt",
                f"Expected the file beside solution.py. Got {error}.",
                "Both questions need the same abstract.",
                "Check where the sample path points when you run from the project root.",
            )
        if isinstance(exc, SocketBlockedError):
            auth_failure("An unexpected network connection was blocked during the demo.")
        if missing_usage:
            output_failure(f"Expected an answer even without a token count. Got {error}.")
        fail(
            12,
            "Running --live",
            f"Expected two replies. The demo stopped with {error}.",
            "The researcher cannot compare the answers.",
            "Check the reported line and the arguments passed to the client and ask().",
        )
    out, err = capsys.readouterr()
    if ADC_MARKER in out + err:
        fail(
            10,
            "Displaying results",
            "Expected private credentials. The output exposed the authentication token.",
            "Someone reading the terminal could copy the credential.",
            "Check which settings and objects you print.",
        )
    return out, err


def test_import_never_starts_the_demo(demo_script, gemini_prompts, capsys):
    run_script(demo_script, capsys, importing=True)
    if gemini_prompts:
        fail(
            8,
            "Importing solution.py",
            f"Expected zero requests. Import sent {len(gemini_prompts)}.",
            "Importing ask() could spend money.",
            "Check when the file starts main().",
        )


def test_running_without_live_sends_nothing(demo_script, gemini_prompts, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", [str(demo_script)])
    run_script(demo_script, capsys)
    if gemini_prompts:
        fail(
            8,
            "Running without --live",
            f"Expected zero requests. The script sent {len(gemini_prompts)}.",
            "A normal run could cost money.",
            "Check when the command-line flag enables the demo.",
        )


def test_demo_uses_adc_without_an_api_key(demo_script, gemini_prompts, capsys):
    out, err = run_script(demo_script, capsys)
    if not gemini_prompts:
        if requires_key(out + err):
            credential_failure("The demo asked for an API key before its first request.")
        fail(
            12,
            "Running --live",
            "Expected two Vertex AI requests. The demo finished without sending either question.",
            "The researcher needs actual responses to compare with the abstract.",
            "Check that --live reaches ask() and invokes the Gemini client.",
        )


@pytest.mark.parametrize("missing_usage", [False, True], ids=["both-totals", "first-total-missing"])
def test_live_command_sends_both_questions_and_displays_usage(
    demo_script, gemini_prompts, capsys, token_counts, missing_usage
):
    if missing_usage:
        token_counts[0] = None
    out, err = run_script(demo_script, capsys, missing_usage=missing_usage)
    if not gemini_prompts and requires_key(out + err):
        credential_failure("The demo asked for an API key before its first request.")
    if len(gemini_prompts) != 2:
        fail(
            12,
            "Running --live",
            f"Expected two requests. Observed {len(gemini_prompts)}.",
            "The researcher needs both questions answered.",
            "Check that --live starts main() and both ask() calls run.",
        )
    for i, prompt in enumerate(gemini_prompts):
        check_prompt(prompt, SAMPLE, QUESTIONS[i], f"Demo question {i + 1}", demo=True)
    if QUESTIONS[0] in gemini_prompts[1] or ANSWERS[0] in gemini_prompts[1]:
        fail(
            5,
            "Second demo request",
            "Expected a fresh request. It included the first question or answer.",
            "The first reply could bias the second.",
            "Check what each invocation includes.",
        )
    for i, answer in enumerate(ANSWERS):
        if answer not in out:
            output_failure(
                f"Expected the answer to question {i + 1} on screen. Its text was missing."
            )
        total = token_counts[i]
        if total is not None and str(total) not in out:
            output_failure(
                f"Gemini returned {total} total tokens for question {i + 1}. That count was missing from the output."
            )


def test_main_uses_ask_with_one_gemini_client(demo_script, gemini_prompts, monkeypatch, capsys):
    spec = spec_from_file_location("lesson", demo_script)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    calls = []
    original_ask = module.ask

    def observe_ask(model, abstract_path, question):
        calls.append((model, abstract_path, question))
        return original_ask(model, abstract_path, question)

    monkeypatch.setattr(module, "ask", observe_ask)
    try:
        module.main()
    except (Exception, SystemExit) as exc:
        if not isinstance(exc, SystemExit) or exc.code not in (None, 0):
            fail(
                8,
                "Calling main()",
                f"Expected main() to run with --live. Got {error_name(exc)}.",
                "The demo needs a callable entry point.",
                "Check whether main() can start without required Python arguments.",
            )
    out, err = capsys.readouterr()
    if not calls and requires_key(out + err):
        credential_failure("The demo asked for an API key before calling ask().")
    if len(calls) != 2:
        fail(
            12,
            "Reusing ask()",
            f"Expected two calls to ask(). Observed {len(calls)}.",
            "The demo must exercise the function the assistant will use.",
            "Check how both questions reach ask() from main().",
        )
    client = calls[0][0]
    if not isinstance(client, ChatGoogleGenerativeAI):
        auth_failure(f"ask() received {type(client).__name__} as its model.")
    for i, (model, path, question) in enumerate(calls):
        if model is not client:
            auth_failure("The second question used a different client.")
        if not isinstance(path, Path) or path.resolve() != demo_script.with_name("sample.txt"):
            fail(
                9,
                f"Demo question {i + 1}",
                "Expected a Path to sample.txt beside solution.py. Received a different input.",
                "The wrong path can select the wrong paper.",
                "Check the abstract_path argument passed to ask().",
            )
        if question != QUESTIONS[i]:
            fail(
                12,
                f"Demo question {i + 1}",
                "Expected the question from the README. The supplied text differed.",
                "The comparison depends on asking about the count first and the model second.",
                "Check the exact wording and order in Step 12.",
            )
