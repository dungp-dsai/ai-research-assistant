# How to generate the next exercise

Write each README for someone who is meeting the concept for the first time. They should understand what they are building, why the research assistant needs it and what to do next. **The README alone must be enough to complete the task.** The learner can look up the library APIs without having to read the tests to discover requirements.

## 1. Select one checklist item

1. **Read [langchain_learning_plan.md](langchain_learning_plan.md) before generating anything.** Use the numbered checklist to choose the topic. Read the surrounding rows to see what the learner has already covered and what comes later.
2. Take the first unchecked numbered row in file order. Keep its ID and topic. Generate a different row only when the learner explicitly requests it. If every row is checked, report completion.
3. Drop leading zeros in folder names. For example, `005` becomes `5` and `010` becomes `10`. Look for the folder and any existing learner work. If the brief and tests already exist, point the learner to the README. Do not skip ahead, overwrite a solution or duplicate the exercise.
4. Inspect the relevant project feature, `pyproject.toml`, the lockfile and the installed public APIs. Check the official docs for version-sensitive behavior. Choose one concrete problem that this topic helps the AI Research Assistant solve.

## 2. Create the brief and tests

Use this layout, replacing `N` everywhere with the unpadded number.

```text
src/exercise/exercise_N/
    README.md             generated brief
    test_exercise_N.py    generated pytest checks
    solution.py           created by the learner
```

Generate only the first two files. Never ship a reference implementation, stub or answer key. Keep `src/exercise_01.py` through `src/exercise_04.py` as historical work. For deployment tasks, name any essential learner-owned files such as a Dockerfile in the brief and test their effect.

## 3. Write the learner's README

Use the checklist ID and a short title. Then use **exactly these three headings in order**. Aim for one screen. Address the learner as “you.”

### What you'll practice

In one or two sentences, name the concept and explain what it does in everyday words. Tell the learner what they will be able to do by the end. A library class name alone is not an explanation.

### Why it matters

Tell a short story about someone using the AI Research Assistant. Give their actual question or input, show what could go wrong and explain how this skill helps. Use two or three short sentences. Skip vague claims like “This improves reliability.”

### Your task

**Every numbered step starts with a reason, followed by one highlighted action.** The “Why it matters” section explains the whole feature. Each step explains why that particular action is needed.

- Start the numbered item with one short sentence about a user need, a problem or what could go wrong. Use everyday language. For setup steps, explain what the file or function is for.
- Leave a blank line, then indent three spaces so the action stays inside the numbered item. Start it with 👉 and **bold the action verb and its object**. Use backticks for exact paths, signatures, input names and exceptions.
- Keep each reason specific. A learner should understand the consequence even if they have never used LangChain.

For example, a step about blank files should read like this.

1. A researcher might upload a blank file by mistake, leaving the assistant with no paper to read.

   👉 **Raise `ValueError`** before calling the model if the file is empty or contains only spaces, tabs or newlines.

Make the first action **Create the file** `src/exercise/exercise_N/solution.py` with the actual folder number. Make the next action **Create a function called** `name(parameters)` with the real signature. Give each additional function, class or file its own step.

Explain what each input means, where it comes from, what to return and how to handle special cases. Include a small example when the format could be unclear.

Adapt the steps to the exercise. Name required LangChain or LangGraph types, but leave the implementation to the learner. Omit imports, method sequences, algorithms, pseudocode and solution snippets.

End with one copyable command under the last step, introduced by “When you're ready, run this from the project root to check your work.” Use the real folder number. This is the only place the learner needs to see pytest. Keep test files, fixtures, scoring, coverage and verification instructions out of the README.

## 4. Example of a learner-facing README

Use this example for tone and structure. Choose a fresh scenario and names for the selected roadmap topic.

````markdown
# 004 · Reuse a prompt across papers

## What you'll practice

You'll build a prompt template. It's a reusable piece of text where you can change the paper and the question while keeping the same instructions.

## Why it matters

A researcher asks the assistant, “Which model did each of these 50 papers use?” If you forget to tell the assistant what to do when a paper leaves that out, it might guess. A template lets you write the rule “Say ‘Not stated’ if the name is missing” once and reuse it for all 50 papers.

## Your task

1. The assistant needs one place to keep the prompt that all 50 papers will use.

   👉 **Create the file** `src/exercise/exercise_4/solution.py`.

2. Different researchers may want different instructions for missing information.

   👉 **Create a function called** `build_prompt(rule)`. The `rule` is the instruction the researcher wants to reuse.

3. The researcher wants to preview the same rule with different papers and questions before paying for a model call.

   👉 **Return a LangChain `PromptTemplate`** without calling a model. It needs two text inputs, `abstract` for the paper summary and `question` for what the researcher wants to know.

4. The researcher needs to see where the paper ends and the question begins.

   👉 **Put each part on its own line** in this order, with no extra newline at the end.

   ```text
   <rule>
   Abstract: <abstract>
   Question: <question>
   ```

5. A paper might use braces in a math expression like `{x, y}`.

   👉 **Keep all three values exactly as written**, including braces and line breaks.

6. Without the paper or the question, the assistant would send an incomplete prompt.

   👉 **Raise `KeyError`** if `abstract` or `question` is missing when someone fills in the template.

7. One researcher may still be using the original rule when another chooses a new one.

   👉 **Keep earlier templates unchanged** when you create a new one.

When you're ready, run this from the project root to check your work.

```sh
uv run --locked python -m pytest -qx src/exercise/exercise_4
```
````

## 5. Author only · Test the concept through behavior

Write the README first. For every requirement, identify the step that explains it and the check that proves it. If a learner would have to open a test to discover an expected name, format, return value or error, clarify the step or remove the hidden requirement.

Use the shared `solution` fixture in [conftest.py](src/exercise/conftest.py) to load the sibling module with network access disabled. It requires no path edits. The `scripted_model` fixture accepts successive replies or exceptions and records snapshots in `.calls`. Use real LangChain or LangGraph objects for the concept being assessed. Replace external services at their boundaries.

1. Test the feature from **Why it matters** with a realistic case. Assert the exact result and the important effects. Name each test after a behavior the learner can recognize.
2. Vary inputs independently. Use an unseen paper, a second question or a changed dependency so a constant answer or a hard-coded template fails.
3. Exercise the boundary that matters, such as missing evidence, literal braces, a duplicate job or a second user's session. Check failure behavior, including the absence of unintended writes, retries or model calls.
4. Inspect order, counts, metadata, state transitions and isolation when they matter to the contract. Use independently known expectations. A type check alone, a nonempty string or a test that merely repeats the implementation is insufficient.
5. Keep tests deterministic and independent. Use temporary files, fixed data, fake clocks and scripted responses as needed. Avoid source inspection, private fields, brittle timing, exact live model prose and reliance on another exercise's solution. Give actionable failure messages without revealing the fix.

For local deployment exercises, keep unit tests offline. Use a separate fixture for local integration that loads the learner module with only the documented local endpoints allowed. Use dummy credentials, unique resources, bounded readiness checks and cleanup even on failure. Test the deployed interface and resulting state. A required service being down must fail clearly. No silent skips, cloud fallback or paid calls. Include any required setup and teardown in the same check workflow.

## 6. Author only · Verify before handing over

- Read the README by itself. Can a beginner say what they are learning, explain why it helps and name the first file and function to create? If anything is unclear, rewrite it.
- Check every numbered task, including setup and error handling. Each needs a concrete reason first and one separate 👉 action underneath.
- Use `uv run --locked python -m pytest -qx src/exercise/exercise_N` with the actual folder number. Run it from the repository root.
- In a disposable copy, run the documented command with no learner file and confirm it fails with the expected path. An incomplete file must also fail.
- In that copy, run a correct implementation and confirm all cases pass together. Try at least two plausible broken implementations, including one that could pass the example in the brief. Confirm the tests catch each for the intended reason. Strengthen the tests if any survive.
- Run collection across `src/exercise` to catch naming conflicts. Leave no solution or temporary resources behind. Point the learner to the README. Keep the verification details separate from their instructions.
- **Leave the checklist unchanged when generating.** Only mark that ID complete after the learner's implementation passes the required command, or on their explicit direction. Record any unverified work honestly. Re-read the plan before selecting the next item.
