import runpy
from pathlib import Path

import pytest
from langchain.messages import AIMessage
from langchain_core.prompt_values import ChatPromptValue
from langchain_core.runnables import Runnable, RunnableLambda

SCRIPT = Path(__file__).with_name("solution.py")
REQUEST = {"abstract": "Nine participants took part.", "question": "How many joined?"}


def check(actual, expected, step, target, case, reason, hint):
    if actual != expected:
        pytest.fail(
            f"Exercise 009 · Step {step} · {target} · {case}\n"
            f"Expected {expected!r}. Observed {actual!r}.\n"
            f"{reason}\n👉 Check {hint}.",
            pytrace=False,
        )


@pytest.fixture
def learner(request, capsys):
    if not SCRIPT.is_file():
        check("missing", "src/exercise/exercise_9/solution.py", 1, "solution.py",
              "loading the exercise", "pytest needs the file to import your code.",
              "the path in Step 1")
    try:
        module = request.getfixturevalue("solution")
    except (SyntaxError, NameError, ImportError) as error:
        check(f"{type(error).__name__}: {error}", "an importable module", "1–4",
              "solution.py", "importing the file", "pytest needs your definitions.",
              "the reported line and the imports")
    output = capsys.readouterr()
    check(output.out + output.err, "", 4, "main()", "importing the file",
          "Importing should make the functions available quietly.", "the final __name__ guard")
    return module


def definition(learner, name, step):
    function = getattr(learner, name, None)
    check(callable(function), True, step, name, "loading the definition",
          "The chain or preview needs this function.", f"the spelling and placement of {name}")
    return function


def chain_with(learner, model):
    chain = definition(learner, "build_chain", 2)(RunnableLambda(model))
    check(isinstance(chain, Runnable), True, 2, "build_chain()", "building the chain",
          "The caller needs a Runnable with invoke() and batch().",
          "how you connect the prompt, model and parser")
    return chain


def test_invoke_passes_filled_messages_and_returns_model_text(learner):
    received = []

    def model(prompt_value):
        received.extend((msg.type, msg.content) for msg in prompt_value.to_messages())
        return AIMessage(content="The model returned nine.")

    result = chain_with(learner, model).invoke(REQUEST)
    check(received, [
        ("system", "Answer the question using only the abstract."),
        ("human", "Abstract: Nine participants took part.\nQuestion: How many joined?"),
    ], 2, "build_chain()", repr(REQUEST),
          "The model needs the rule and this paper's question.", "the prompt roles and placeholders")
    check(result, "The model returned nine.", 2, "build_chain()", repr(REQUEST),
          "The chain returns the reply as plain text.", "the supplied model and final parser step")


def test_batch_returns_one_reply_per_request_in_input_order(learner):
    other = {"abstract": "Follow-up took three weeks.", "question": "How long was follow-up?"}

    def model(prompt_value):
        return AIMessage(content=prompt_value.to_messages()[-1].content)

    replies = chain_with(learner, model).batch([other, REQUEST])
    check(replies, [
        "Abstract: Follow-up took three weeks.\nQuestion: How long was follow-up?",
        "Abstract: Nine participants took part.\nQuestion: How many joined?",
    ], 2, "build_chain()", "batching two different papers",
          "Each reply must match its input.", "which template values are filled for each request")


@pytest.mark.parametrize("missing", ["abstract", "question"])
def test_missing_input_stops_before_model(learner, missing):
    calls = []

    def model(prompt_value):
        calls.append(prompt_value)
        return AIMessage(content="A model reply.")

    chain = chain_with(learner, model)
    incomplete = {key: value for key, value in REQUEST.items() if key != missing}
    try:
        chain.invoke(incomplete)
    except KeyError:
        observed = "KeyError"
    except Exception as error:
        observed = type(error).__name__
    else:
        observed = "no exception"
    check((observed, len(calls)), ("KeyError", 0), 2, "build_chain()",
          f"omitting {missing}", "The model needs a complete request.",
          "whether the template requires both fields and runs first")


def test_preview_uses_the_current_human_message(learner):
    from langchain.messages import HumanMessage, SystemMessage

    prompt = ChatPromptValue(messages=[
        SystemMessage(content="Read the supplied paper."),
        HumanMessage(content="Abstract: Follow-up lasted a month.\nQuestion: How long?"),
    ])
    result = definition(learner, "preview_reply", 3)(prompt)
    check(isinstance(result, AIMessage), True, 3, "preview_reply()", "previewing a filled prompt",
          "The stand-in supplies the kind of reply the parser can read.", "the AIMessage return value")
    check(result.content, "Preview of request:\nAbstract: Follow-up lasted a month.\nQuestion: How long?",
          3, "preview_reply()", "previewing a new paper",
          "The echo lets the reader inspect the current request.", "which message you read")


def test_script_shows_single_and_batch_output(learner, capsys):
    definition(learner, "main", 4)
    try:
        runpy.run_path(str(SCRIPT), run_name="__main__")
    except Exception as error:
        check(type(error).__name__, "a completed preview", 4, "main()", "running solution.py",
              "The demo should print results from both methods.", "the calls to invoke() and batch()")
    first = "Preview of request:\nAbstract: The study enrolled 24 volunteers.\nQuestion: How many people joined?"
    second = "Preview of request:\nAbstract: The follow-up lasted six weeks.\nQuestion: How long was the follow-up?"
    check(capsys.readouterr().out.strip(),
          f"Single request\n{first}\n\nBatch of two requests\n{first}\n{second}",
          4, "main()", "running solution.py", "The demo should show one result and then two in order.",
          "the sample requests, print calls and final __name__ guard")
