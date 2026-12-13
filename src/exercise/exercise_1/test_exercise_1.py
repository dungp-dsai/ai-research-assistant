import pytest
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage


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


def test_works_with_a_langchain_chat_model(solution, tmp_path):
    path = tmp_path / "sample.txt"
    path.write_text("The study covered Python.", encoding="utf-8")
    model = FakeMessagesListChatModel(responses=[AIMessage("Python only.")])
    reply, text = solution.ask(model, path, "Scope?")
    assert isinstance(reply, AIMessage)
    assert text == reply.content == "Python only."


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
