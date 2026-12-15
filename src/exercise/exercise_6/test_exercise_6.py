import runpy
from pathlib import Path

import pytest
from langchain_core.example_selectors import BaseExampleSelector
from langchain_core.prompts import ChatPromptTemplate, FewShotChatMessagePromptTemplate

RULE = (
    "Answer only from the abstract for the current question. "
    "If it leaves out the answer, reply Not stated."
)
ROWS = (
    {"topic": "duration", "abstract": "The trial ran for 10 days.",
     "question": "How long was the trial?", "answer": "10 days."},
    {"topic": "location", "abstract": "The trial took place in Toronto.",
     "question": "Where was the trial run?", "answer": "Toronto."},
    {"topic": "duration", "abstract": "Adults joined the trial.",
     "question": "How long was the trial?", "answer": "Not stated."},
)


def check(actual, expected, step, target, case, reason, next_check):
    if actual != expected:
        pytest.fail(
            f"Exercise 006 · Step {step} · {target} · {case}\n"
            f"Expected {expected!r}. Observed {actual!r}.\n"
            f"{reason}\n👉 Check {next_check}.",
            pytrace=False,
        )


@pytest.fixture
def learner(request, capsys):
    if not request.path.with_name("solution.py").is_file():
        pytest.fail(
            "Exercise 006 · Step 1 · solution.py\n"
            "Expected src/exercise/exercise_6/solution.py. Observed no file there.\n"
            "pytest needs your file to load the tutorial code.\n"
            "👉 Check the file path in Step 1.",
            pytrace=False,
        )
    try:
        module = request.getfixturevalue("solution")
    except Exception as error:
        pytest.fail(
            f"Exercise 006 · Steps 1–5 · Importing solution.py\n"
            f"Expected the file to load. Observed {type(error).__name__}: {error}.\n"
            "pytest needs to import the definitions before it can run them.\n"
            "👉 Check the reported line or name.",
            pytrace=False,
        )
    check(capsys.readouterr().out, "", 5, "main()", "importing the file",
          "Importing should make the functions available quietly.", "the final __name__ guard")
    return module


def get_definition(module, name, step):
    value = getattr(module, name, None)
    check(callable(value), True, step, name, "loading the definition",
          "The preview needs this definition to run.", f"the placement and spelling of {name}")
    return value


@pytest.fixture
def selector(learner):
    constructor = get_definition(learner, "TopicSelector", 2)
    check(issubclass(constructor, BaseExampleSelector), True, 2, "TopicSelector",
          "creating the selector", "LangChain expects its selector interface.",
          "the base class of TopicSelector")
    return constructor([row.copy() for row in ROWS])


def test_selects_all_matching_rows_in_order(selector):
    for inputs, expected in [
        ({"topic": "duration"}, [ROWS[0], ROWS[2]]),
        ({"topic": "location"}, [ROWS[1]]),
        ({"topic": "unknown"}, []),
        ({}, []),
    ]:
        check(selector.select_examples(inputs), expected, 2, "TopicSelector",
              f"selecting with {inputs!r}", "The topic controls which examples are shown.",
              "the topic match and the order of returned examples")


def test_adds_an_example_to_selection(selector):
    added = dict(ROWS[0], answer="12 days.")
    selector.add_example(added)
    check(selector.select_examples({"topic": "duration"}), [ROWS[0], ROWS[2], added],
          2, "add_example()", "adding a third duration example",
          "New examples should be available on the next request.",
          "the list used by both selector methods")


@pytest.fixture
def prompt(learner, selector):
    return get_definition(learner, "build_prompt", 3)(selector)


def test_builds_a_few_shot_chat_template(prompt):
    check(isinstance(prompt, ChatPromptTemplate), True, 3, "build_prompt()",
          "building the outer prompt", "The outer template combines role-based messages.",
          "the object returned by build_prompt()")
    check(any(isinstance(part, FewShotChatMessagePromptTemplate) for part in prompt.messages),
          True, 3, "build_prompt()", "looking for the example template",
          "The few-shot template renders the selected examples on each request.",
          "whether the few-shot template is between the rule and current question")


def test_renders_new_inputs_and_preserves_message_roles(learner, prompt):
    render = get_definition(learner, "render_prompt", 4)
    for topic, rows in [("location", [ROWS[1]]), ("duration", [ROWS[0], ROWS[2]])]:
        expected = [("system", RULE)]
        for row in rows:
            expected.extend([
                ("human", f"Abstract: {row['abstract']}\nQuestion: {row['question']}"),
                ("ai", row["answer"]),
            ])
        expected.append(("human", "Abstract: New abstract {draft}.\nQuestion: What's reported?"))
        actual = render(prompt, topic, "New abstract {draft}.", "What's reported?")
        check(isinstance(actual, list), True, 4, "render_prompt()", f"rendering {topic}",
              "The preview loops over a list of messages.", "the return value of format_messages()")
        check([(msg.type, msg.content) for msg in actual], expected,
              4, "render_prompt()", f"rendering {topic}",
              "The selected examples should come before the current request.",
              "the values passed to format_messages() and the template order in Step 3")


def test_unknown_topic_keeps_the_current_request(learner, prompt):
    render = get_definition(learner, "render_prompt", 4)
    messages = render(prompt, "unknown", "Adults joined.", "Who joined?")
    check([(msg.type, msg.content) for msg in messages],
          [("system", RULE), ("human", "Abstract: Adults joined.\nQuestion: Who joined?")],
          4, "render_prompt()", "rendering an unknown topic",
          "A request can still use the rule when there are zero matching examples.",
          "the empty selection in Step 2 and the final human message in Step 3")


def test_script_previews_both_topics(learner, capsys):
    runpy.run_path(str(Path(__file__).with_name("solution.py")), run_name="__main__")
    output = capsys.readouterr().out
    for topic, answer, question in [
        ("sample_size", "24 volunteers.", "How many people participated?"),
        ("limitations", "Recruitment from one hospital.", "Which limitation did the authors report?"),
    ]:
        block = output.partition(f"Topic: {topic}\n")[2].split("Topic: ", 1)[0].strip()
        check(f"ai: {answer}" in block and "ai: Not stated." in block
              and block.endswith(f"human: Abstract: The study surveyed 80 participants.\nQuestion: {question}"),
              True, 5, "main()", f"previewing {topic}",
              "The preview should show the selected examples and the new question.",
              "the topic passed to render_prompt() and the printed messages")
