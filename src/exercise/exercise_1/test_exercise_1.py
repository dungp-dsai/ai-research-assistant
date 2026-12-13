import json
import runpy
import shutil
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import httpx
import pytest
from langchain_core.messages import AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI

QUESTIONS = (
    "How many GPUs did the team use for English-to-French training?",
    "Which GPU model did the team use for English-to-French training?",
)
TEST_KEY = "offline-exercise-key"


@pytest.fixture(autouse=True)
def isolated_environment(monkeypatch, socket_disabled):
    """Never use the learner's credentials or make a network request."""
    monkeypatch.setenv("GOOGLE_API_KEY", TEST_KEY)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("PYTHON_DOTENV_DISABLED", "1")
    monkeypatch.setenv("GOOGLE_GENAI_USE_VERTEXAI", "false")
    monkeypatch.setenv("GOOGLE_GENAI_HTTP_CLIENT", "httpx")


def assert_request(prompt, abstract, question):
    assert isinstance(prompt, str), "Send the model one plain string"
    assert prompt.count(abstract) == 1, "Include the current abstract once, unchanged"
    assert prompt.count(question) == 1, "Include the current question once, unchanged"


def test_same_question_after_replacing_the_paper(solution, scripted_model, tmp_path):
    path = tmp_path / "paper.txt"
    question = "How many questions did this study use?"
    first = "We evaluated retrieval on 200 questions."
    second = "The second study used 48 questions."
    replies = [
        AIMessage("200 questions.", id="r1"),
        AIMessage("48 questions.", id="r2"),
    ]
    model = scripted_model(*replies)

    for number, abstract in enumerate([first, second], start=1):
        path.write_text(abstract, encoding="utf-8")
        result = solution.ask(model, path, question)
        assert len(model.calls) == number, "Call the model once per question"
        assert_request(model.calls[-1], abstract, question)
        assert isinstance(result, tuple) and len(result) == 2, "Return (reply, text)"
        reply, text = result
        assert reply is replies[number - 1], "Keep the original AIMessage"
        assert text == reply.content

    assert first not in model.calls[1], "The earlier paper leaked into the next request"
    assert replies[0].content not in model.calls[1], "Leave out the previous reply"


def test_keeps_unicode_braces_and_whitespace(solution, scripted_model, tmp_path):
    path = tmp_path / "résumé.txt"
    abstract = " Étude de {retrieval}\n言語: 日本語\n"
    question = "  Quelle langue a été étudiée ?  "
    path.write_text(abstract, encoding="utf-8")
    model = scripted_model(AIMessage("日本語"))
    _, text = solution.ask(model, path, question)
    assert text == "日本語"
    assert len(model.calls) == 1
    assert_request(model.calls[0], abstract, question)


def test_second_question_uses_the_same_source_but_no_previous_turn(
    solution, scripted_model, tmp_path
):
    path = tmp_path / "study.txt"
    abstract = "The 200 questions all concerned Python."
    path.write_text(abstract, encoding="utf-8")
    model = scripted_model(AIMessage("Two hundred."), AIMessage("Python only."))
    first = solution.ask(model, path, "Sample size?")
    second = solution.ask(model, path, "What was the limitation?")
    assert first[1] == "Two hundred." and second[1] == "Python only."
    assert len(model.calls) == 2
    assert_request(model.calls[0], abstract, "Sample size?")
    assert_request(model.calls[1], abstract, "What was the limitation?")
    assert "Sample size?" not in model.calls[1]
    assert "Two hundred." not in model.calls[1]


def test_uses_the_supplied_model_even_for_identical_inputs(
    solution, scripted_model, tmp_path
):
    path = tmp_path / "paper.txt"
    path.write_text("We used 12 examples.", encoding="utf-8")
    for reply in [AIMessage("12"), AIMessage("Twelve examples.")]:
        model = scripted_model(reply)
        message, text = solution.ask(model, path, "Sample size?")
        assert len(model.calls) == 1, "Use the model supplied for this request"
        assert message is reply and text == reply.content


def test_preserves_metadata_and_all_visible_blocks(solution, scripted_model, tmp_path):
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
    original = reply.model_copy(deep=True)
    model = scripted_model(reply)
    message, text = solution.ask(model, path, "What changed?")
    assert message is reply, "Return the original message, including its metadata"
    assert message == original, "Keep the original message unchanged"
    assert text == "62% → 78%.", "Return all visible text in order without the image"
    assert len(model.calls) == 1


@pytest.mark.parametrize(
    "source, question",
    [
        ("", "Scope?"),
        (" \n\t", "Limitations?"),
        ("Only Python.", ""),
        ("Only Python.", " \t"),
    ],
    ids=["empty-file", "whitespace-file", "empty-question", "whitespace-question"],
)
def test_no_model_cost_for_blank_inputs(
    solution, scripted_model, tmp_path, source, question
):
    path = tmp_path / "abstract.txt"
    path.write_text(source, encoding="utf-8")
    model = scripted_model()
    with pytest.raises(ValueError):
        solution.ask(model, path, question)
    assert model.calls == []


def test_missing_source_never_reaches_model(solution, scripted_model, tmp_path):
    model = scripted_model()
    with pytest.raises(FileNotFoundError):
        solution.ask(model, tmp_path / "missing.txt", "How many trials?")
    assert model.calls == []


def test_timeout_is_visible_to_caller(solution, scripted_model, tmp_path):
    path = tmp_path / "paper.txt"
    path.write_text("Small sample.", encoding="utf-8")
    error = TimeoutError("model unavailable")
    model = scripted_model(error)
    with pytest.raises(TimeoutError) as caught:
        solution.ask(model, path, "Sample size?")
    assert caught.value is error, "Let the caller receive the original timeout"
    assert len(model.calls) == 1, "Do not retry a timed-out request"


@pytest.fixture
def demo_script(solution, tmp_path, monkeypatch):
    """Run the demo in a disposable project, even before sample.txt exists."""
    folder = tmp_path / "src/exercise/exercise_1"
    folder.mkdir(parents=True)
    script = folder / "solution.py"
    shutil.copyfile(solution.__file__, script)
    (folder / "sample.txt").write_text(
        "English-to-French training used 12 GPUs.\nStudy {A}.", encoding="utf-8"
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", [str(script), "--live"])
    return script


@pytest.fixture
def token_counts():
    return [431, 527]


@pytest.fixture
def gemini_prompts(monkeypatch, token_counts):
    """Let LangChain and Google's SDK build real requests. Stop at HTTP."""
    prompts = []
    answers = ["A dozen devices.", "No hardware name given."]

    def respond(transport, request):
        assert request.url.host == "generativelanguage.googleapis.com"
        if request.headers.get("x-goog-api-key") != TEST_KEY:
            pytest.fail("Use the Gemini Developer API key from the environment")
        index = len(prompts)
        assert index < 2, "The demo should make only two requests"
        contents = json.loads(request.read())["contents"]
        assert len(contents) == 1, "Each question should start a fresh conversation"
        prompts.append(contents[0]["parts"][0]["text"])
        content = {"role": "model", "parts": [{"text": answers[index]}]}
        body = {"candidates": [{"content": content, "finishReason": "STOP"}]}
        total = token_counts[index]
        if total is not None:
            body["usageMetadata"] = {
                "promptTokenCount": total - 5,
                "candidatesTokenCount": 5,
                "totalTokenCount": total,
            }
        return httpx.Response(200, json=body)

    monkeypatch.setattr(httpx.HTTPTransport, "handle_request", respond)
    return prompts


def run_script(script, *, allow_error=False):
    """Support scripts that return normally and scripts that exit explicitly."""
    try:
        runpy.run_path(str(script), run_name="__main__")
    except SystemExit as exc:
        if not allow_error:
            assert exc.code in (None, 0), f"Demo exited with {exc.code}"
        return str(exc.code)
    return ""


def test_import_never_starts_the_demo(demo_script, gemini_prompts):
    # Even an importing program might use a flag called --live.
    runpy.run_path(str(demo_script), run_name="imported_lesson")
    assert gemini_prompts == [], "Importing the file must not send any questions"


def test_running_without_live_sends_nothing(demo_script, gemini_prompts, monkeypatch):
    monkeypatch.setattr(sys, "argv", [str(demo_script)])
    run_script(demo_script, allow_error=True)
    assert gemini_prompts == [], "Only --live should send requests"


def test_missing_key_stops_before_sending(
    demo_script, gemini_prompts, monkeypatch, capsys
):
    monkeypatch.delenv("GOOGLE_API_KEY")
    reason = run_script(demo_script, allow_error=True)
    out, err = capsys.readouterr()
    assert gemini_prompts == []
    assert "GOOGLE_API_KEY" in out + err + reason, "Name the missing setting"


def test_live_command_sends_both_questions_and_displays_usage(
    demo_script, gemini_prompts, capsys
):
    abstract = demo_script.with_name("sample.txt").read_text(encoding="utf-8")
    run_script(demo_script)
    out, err = capsys.readouterr()
    assert TEST_KEY not in out + err, "Keep the API key out of the output"
    assert len(gemini_prompts) == 2, "The --live command should ask both questions"
    for prompt, question in zip(gemini_prompts, QUESTIONS, strict=True):
        assert_request(prompt, abstract, question)
    assert QUESTIONS[0] not in gemini_prompts[1]
    assert "A dozen devices." not in gemini_prompts[1]
    assert (
        "A dozen devices." in out and "No hardware name given." in out
    ), "Print both answers returned by the model"
    assert "431" in out and "527" in out, "Show the total token count for each reply"


def test_missing_usage_does_not_hide_the_answer(
    demo_script, gemini_prompts, token_counts, capsys
):
    token_counts[0] = None
    run_script(demo_script)
    output = capsys.readouterr().out
    assert "A dozen devices." in output, "Show the answer even without a token count"
    assert "No hardware name given." in output and "527" in output


def test_main_uses_ask_with_one_gemini_client(demo_script, gemini_prompts, monkeypatch):
    spec = spec_from_file_location("lesson", demo_script)
    lesson = module_from_spec(spec)
    spec.loader.exec_module(lesson)
    calls = []
    original_ask = lesson.ask

    def observe_ask(model, abstract_path, question):
        calls.append((model, abstract_path, question))
        return original_ask(model, abstract_path, question)

    monkeypatch.setattr(lesson, "ask", observe_ask)
    lesson.main()
    assert len(calls) == 2, "Use your ask function for both demo questions"
    client = calls[0][0]
    assert isinstance(client, ChatGoogleGenerativeAI)
    for (model, path, question), expected in zip(calls, QUESTIONS, strict=True):
        assert model is client, "Reuse the same Gemini client"
        assert isinstance(path, Path) and path.resolve() == demo_script.with_name(
            "sample.txt"
        )
        assert question == expected
