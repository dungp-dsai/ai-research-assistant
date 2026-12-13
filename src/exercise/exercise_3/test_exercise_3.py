import pytest
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

RULE = 'Answer only from the abstract. If the answer is missing, say "Not stated".'


def test_follow_up_includes_the_actual_answer_with_metadata(solution, scripted_model):
    first = AIMessage(
        content=[{"type": "text", "text": "62% and 78%."}],
        id="turn-1",
        response_metadata={"model": "offline", "tokens": 7},
    )
    original = first.model_copy(deep=True)
    second = AIMessage("16 percentage points.", id="turn-2")
    model = scripted_model(first, second)
    follow_up = "How many percentage points did it improve?"
    result = solution.ask_follow_up(
        model, "Accuracy rose from 62% to 78%.", "Scores?", follow_up
    )

    assert isinstance(result, tuple) and len(result) == 2
    assert result[0] is first and first == original
    assert result[1] is second
    assert len(model.calls) == 2
    opening, history = model.calls
    assert isinstance(opening, list) and len(opening) == 2
    assert isinstance(opening[0], SystemMessage) and opening[0].content == RULE
    assert isinstance(opening[1], HumanMessage)
    assert (
        opening[1].content
        == "Abstract: Accuracy rose from 62% to 78%.\nQuestion: Scores?"
    )
    assert isinstance(history, list) and len(history) == 4
    assert history[:2] == opening
    assert history[2] == original
    assert isinstance(history[3], HumanMessage) and history[3].content == follow_up


def test_no_history_leaks_between_papers_on_the_same_model(solution, scripted_model):
    replies = [
        AIMessage(text, id=str(i)) for i, text in enumerate(["12", "6", "50", "25"])
    ]
    model = scripted_model(*replies)
    for size in (12, 50):
        solution.ask_follow_up(model, f"N = {size}", "Size?", "Half of that?")

    assert len(model.calls) == 4
    for offset, size in [(0, 12), (2, 50)]:
        opening, history = model.calls[offset : offset + 2]
        assert [m.type for m in opening] == ["system", "human"]
        assert opening[0].content == RULE
        assert opening[1].content == f"Abstract: N = {size}\nQuestion: Size?"
        assert history[:2] == opening
        assert len(history) == 4 and history[2] == replies[offset]
        assert (
            isinstance(history[3], HumanMessage)
            and history[3].content == "Half of that?"
        )


@pytest.mark.parametrize("turn", [1, 2])
def test_stops_at_the_failed_turn(solution, scripted_model, turn):
    timeout = TimeoutError("model offline")
    earlier = [AIMessage("10")] if turn == 2 else []
    model = scripted_model(*earlier, timeout)
    with pytest.raises(TimeoutError) as caught:
        solution.ask_follow_up(model, "N = 10", "Size?", "Double it?")
    assert caught.value is timeout
    assert len(model.calls) == turn
