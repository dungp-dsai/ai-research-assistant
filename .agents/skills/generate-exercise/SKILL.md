---
name: generate-exercise
description: Create, regenerate, or revise a numbered AI Research Assistant roadmap exercise under src/exercise, including its five-minute lesson, hands-on practice, and pytest checks. Use for exercise authoring requests such as “generate the next exercise” or “regenerate exercise 2”. Leave learner troubleshooting and solution writing outside this workflow.
---

# How to generate the next exercise

Read all eight sections through the handover checklist before authoring, including the author-only instructions. Run commands from the AI Research Assistant repository root. Resolve Markdown links relative to this skill directory.

For a requested revision, inspect the existing README, tests and learner files first. Treat a request to improve an exercise as permission to revise its brief and checks within the requested scope. Preserve learner work. In each step, make clear which file or function the learner is working in.

**Start with what the learner should experience.** They should use the real API, see what happens, change one input and understand the difference. Pytest verifies their work afterward. The README must be enough to build the feature. If a check fails, the terminal message alone must explain why and where to look next.

**Every behavior that can fail a test must be explicit in a numbered README step before the learner starts.** A failure message can remind the learner of a requirement. It must never be the first place they discover it.

## 1. Choose the topic and the experience

1. **Read [langchain_learning_plan.md](../../../langchain_learning_plan.md) first.** Select the first unchecked numbered row in file order unless the learner requests a specific exercise. Keep its ID and topic. Check the surrounding rows for prerequisites. If every row is checked, report completion.
2. Drop leading zeros in paths. For example, `005` becomes `5`. If the brief and tests already exist, point to the README unless the learner requests regeneration. Preserve learner code and progress.
3. Inspect the relevant project feature, `pyproject.toml`, lockfile and installed APIs. Check official docs for version-sensitive behavior. Pick one realistic problem the AI Research Assistant needs to solve.
4. Decide what the learner will **run, observe and compare** before designing the tests. Ask yourself, “If pytest disappeared, would this still teach the skill?”

## 2. Give the learner a real run

- **For model calls**, have the learner configure a real client, send a request through their own function and inspect the response. For example, ask Gemini a question the abstract answers, then ask for a fact it leaves out. Compare both replies with the abstract.
- **For local concepts**, use the real LangChain or LangGraph API directly. Render a prompt, search actual documents or run a graph and inspect its state. A prompt-formatting exercise can show the rendered messages without paying for inference.
- **For integrations**, use the actual SDK and the environment named in the roadmap. For local AWS exercises, use Floci and inspect the resulting objects, jobs or events. Say which behavior is emulated. Keep cloud endpoints out of local exercises.
- **For data**, prefer a short public paper, a project document or an input the learner chooses. Supply a usable sample or a clear way to obtain it. Label fictional examples. Check that a fresh checkout has everything the instructions assume.
- **For live services**, state the provider, required settings, approximate number of calls, what data leaves the machine and whether usage may cost money. Keep secrets out of source, prompts and output.
- **Make live requests deliberate.** Give the learner an explicit run command. Importing the module or running the standard checks must never spend money. If credentials are missing, explain what to configure. Never silently substitute a canned answer or claim a live call succeeded.

### Gemini through Vertex AI

Use **Vertex AI with the learner's Google Cloud project** for every Gemini exercise. For chat, use `ChatGoogleGenerativeAI` with `project` set to the learner's project ID, `vertexai=True` and a Gemini model available in that project. Use a placeholder such as `<your-project-id>` in examples. [LangChain Gemini integration](https://docs.langchain.com/oss/python/integrations/chat/google_generative_ai)

The project ID tells Google which project to use. **Application Default Credentials (ADC)** identify the caller. Reuse the learner's existing ADC setup. For first-time local setup, sign in with `gcloud auth application-default login` using an account with Vertex AI access. Let the Google SDK obtain and refresh credentials. Never ask learners to supply an API key or paste an access token. [Google Cloud local ADC setup](https://cloud.google.com/docs/authentication/set-up-adc-local-dev-environment)

## 3. Create the exercise

Replace `N` with the unpadded number.

```text
src/exercise/exercise_N/
    README.md             generated instructions
    test_exercise_N.py    generated verification
    solution.py           created by the learner
```

Generate only the README and pytest file. Leave the implementation to the learner. For deployment work, name any additional files the learner needs to create and verify their effect.

Keep the runnable example and the reusable function in the same `solution.py`. The example must call the function the learner wrote. A separate demo that bypasses the function could appear to work while the feature remains broken.

## 4. Write the learner's README

Use the checklist ID and a short title. Then use **exactly these four headings in order**. Write directly to the learner in plain language.

### 5-minute lesson

**Teach the concept before asking the learner to build anything.** Put this section directly below the title. Allow up to five minutes to read, study the example and think through one question. Aim for 150–300 words. Use fewer when the idea is simple.

1. Start with a question the learner can picture. Connect it to something they already know, then define each new term in everyday language.
2. Walk through one small AI Research Assistant example. Show what goes in, what each part does and what comes out. Use concrete values so the learner can follow the idea without running code.
3. If the relationships are easier to see than to describe, draw a small diagram in a fenced Markdown `text` or `mermaid` block. Label the arrows or branches and explain the main takeaway in one sentence. Skip the diagram when prose is clearer.
4. End with **Quick check**. Change one detail in the example and ask the learner to predict the result. Give a short answer with the reason on the next line. Pick a question that clears up a common misunderstanding.

Keep the lesson self-contained. Save setup, commands and required behavior for the numbered tasks. Leave the implementation for the learner to discover. A diagram or quick check must never be the only place a requirement appears.

### What you'll practice

In one or two sentences, describe what the learner will build and what they can observe when they run it. Avoid repeating the lesson.

### Why it matters

**Answer the learner's question, “Why do I need to learn this concept to build the AI Research Assistant?”** Assume they can already do the previous exercise. Explain what becomes difficult with that approach and what this skill lets them do next.

- Set up one concrete situation in the AI Research Assistant. Name the feature and show the researcher's question, input or decision.
- Write two short scenarios under separate **Without [concept]** and **With [concept]** labels. Keep the task and starting data the same so the learner can see what the concept changes. For a chat feature, write both scenarios as short dialogues. For other features, show the input, action and visible result in each scenario. Give each scenario its own block of text.
- In **Without**, show what the assistant receives or does and what the researcher sees when the limitation occurs. In **With**, show the specific change the developer makes and how it affects the same task. End with one plain sentence explaining why the outcomes differ or why the change matters to the researcher.
- Label illustrative model replies as possible replies. Describe the input or behavior the developer controls and leave room for the model's wording or answer to vary.

Keep the setup and both scenarios brief enough to read before starting the tasks. See the two conversations in [Exercise 003](../../../src/exercise/exercise_3/README.md#why-it-matters) for an example.

### Your task

**Give every numbered step a reason, a specific action and a separate expected result.** Use the same order each time.

- **Make “Your task” usable on its own.** A learner who starts at this heading should have everything needed to follow the steps in order. Put each required input, prompt, rule, sample value, file path, command and expected result in the step where it is used. Repeat exact text from the lesson when the task needs it. Replace directions like “use the rule from the lesson” or “use the example above” with the actual text or values. For data the learner must fetch, give the source and say exactly what to copy or save in that step.
- Start the action with `👉 **Action**` and a direct verb such as “Create,” “Configure,” “Call” or “Run.” Name the file, function or object to work on and give the relevant inputs. Avoid vague actions like “handle missing values” or “make it work.”
- Add a separate `**Expected result**` paragraph. State what should exist, be returned, be printed, change or raise an error after the action. For formatting or edge cases, show a concrete input and its exact output or exception. Keep implementation choices open where the exercise allows them.
- Give one short reason in everyday words. Explain the user need, the purpose of a file or function, or the consequence of getting something wrong.
- Indent the action and expected result to align with the first word of the numbered step. Leave a blank line before each. Use backticks for exact paths, names and exceptions.
- Start with **Create the file** and its exact path, then **Create a function called** and its signature. Give each additional file, function or class its own step. Explain where each argument comes from, what to return and how to handle relevant failures.
- Make the learner responsible for the API skill in the roadmap. If the skill is chat model invocation, include creating a real model and calling it. Avoid instructions like “The tests give you a model.” Explain how the learner's own program supplies that model.
- Include a runnable example with a concrete input, one change to try and a specific observation. Ask the learner to notice something meaningful, such as whether both questions received the same evidence or which node ran after a decision.
- State the required public API or object when it is the learning goal. Leave imports, method sequences, algorithms, pseudocode and solution snippets out of the brief.

**Explain edge cases in the step where they matter.** Phrases like “when available” or “handle errors gracefully” leave the learner guessing. For each case the exercise checks, answer these questions in plain language.

- What can happen? Name the input or field and its possible value, such as an empty string, whitespace or `None`.
- What should the program return, display or raise? Identify what remains useful when part of a response is missing.
- What happens next? Say whether to continue, stop, skip a call or retry. For multiple items, give one example where only one item has the problem.
- Which choices are optional? If the learner can omit a value or show a fallback message, say so. Allow both in the checks. Leave the choice of control flow and exception handling to the learner.

Put the practice command in the relevant step. For a local script, use `uv run --locked python src/exercise/exercise_N/solution.py`. For a paid or external request, add `--live` and describe what that flag does. Give any necessary setup before that command.

Finish with “When you're ready, run this from the project root to check your work.” Follow it with the single pytest command shown below, using the actual folder number. This is the only place the learner needs to see pytest. Keep mocks, fixtures, grading and test design out of the README.

## 5. Example of a learner-facing README

Use this example for tone and structure. Choose inputs and observations that fit the selected topic.

````markdown
# 001 · Ask a chat model about a paper

## 5-minute lesson

When a chat model answers a question, what comes back besides the words on your screen?

Imagine a fictional abstract that says “We trained on four GPUs.” You send that sentence and the question “How many GPUs did the team use?” to Gemini. Sending the input and getting a reply is one **model invocation**.

LangChain represents the reply as an **`AIMessage`**. Think of it as a record with several parts. In this example the answer comes in two pieces, and the model also reports usage.

```text
Abstract + question
        │ one request
        ▼
      Gemini
        │ one reply
        ▼
    AIMessage
        ├── Answer text ──── "Four " + "GPUs."
        └── Usage details ── 42 tokens (example total)
```

The researcher reads “Four GPUs.” The assistant can also use the **metadata**, which describes the request and reply. A **token** is a unit of text the model processes, sometimes just part of a word. The total can include both the input and the generated answer, so even a short answer can have a large token count.

**Quick check** — What if the same reply arrives without usage details? Did the model use zero tokens?

**Answer** — The count is unknown. The answer text is still available because it lives in a separate part of the reply.

## What you'll practice

You'll use LangChain to ask Gemini two questions through Vertex AI. You'll see the answer text and the extra information that comes back with it, such as token usage.

## Why it matters

A researcher asks the AI Research Assistant, “How many GPUs did the team use?” and plans to ask the same question about 100 papers.

**Without keeping the full reply**

The assistant shows a possible reply, “Eight GPUs.” When the researcher asks what that request used, the program has only the answer text left.

**With the full reply**

The assistant shows the same answer and can also report usage when Gemini supplies it. For example, it can show 400 input tokens and 20 output tokens for the request.

The researcher can use that first request's usage to estimate the cost of reviewing the remaining papers.

## Your task

1. The assistant needs a place for the code that answers questions about one paper.

   👉 **Action** — Create the file `src/exercise/exercise_1/solution.py`.

   **Expected result** — The file exists at the exact path above.

2. Researchers may ask the same question about different papers.

   👉 **Action** — Create a function called `ask(model, abstract_path, question)`. It receives a chat model, a `pathlib.Path` to the abstract and a question string.

   **Expected result** — `solution.py` exposes a callable `ask` that accepts those three arguments.

3. A researcher might replace the paper but keep the same filename.

   👉 **Action** — Read the current UTF-8 file every time. If it is missing, let `FileNotFoundError` reach the caller before contacting the model.

   **Expected result** — Each call uses the current contents of the file. A missing file raises `FileNotFoundError` before any model request.

4. A blank file or question would waste a model call.

   👉 **Action** — Raise `ValueError` before calling the model if either input is empty or contains only whitespace.

   **Expected result** — An empty or whitespace-only abstract or question raises `ValueError` and sends zero requests.

5. Earlier questions could influence the answer to a new one.

   👉 **Action** — Call the supplied model once with one plain string containing the current abstract and question once each, unchanged. Leave out previous requests and replies.

   **Expected result** — The model receives one string with the exact current abstract and question. Earlier turns are absent.

6. A second request after a timeout could cost money.

   👉 **Action** — Let the original `TimeoutError` reach the caller without retrying.

   **Expected result** — If the model times out, the caller receives that same `TimeoutError` after one request.

7. The researcher wants to read the answer, while the assistant needs the full reply to track usage.

   👉 **Action** — Return `(reply, text)`. Keep the original LangChain `AIMessage` as `reply`. Include all visible text in order in `text`, leaving out images and metadata.

   **Expected result** — The first item is the original reply. The second is a string with its visible text in order.

8. You need a way to try your function without sending requests whenever another file imports it.

   👉 **Action** — Create a function called `main()` that runs your example only when you start the script with `--live`.

   **Expected result** — Importing the file or running it without `--live` sends zero requests.

9. Both questions need the same evidence.

   👉 **Action** — Save the abstract of [Attention Is All You Need](https://arxiv.org/abs/1706.03762) in `src/exercise/exercise_1/sample.txt`. Copy only the abstract.

   **Expected result** — `src/exercise/exercise_1/sample.txt` contains only the paper abstract.

10. Google Cloud needs to know who is making the request.

    👉 **Action** — Use Application Default Credentials (ADC) with an account that has Vertex AI access. For first-time local setup, run `gcloud auth application-default login`. Let the SDK handle authentication and keep credentials private.

    **Expected result** — The Google SDK authenticates using ADC with API keys unset.

11. Vertex AI needs to know which Google Cloud project to use.

    👉 **Action** — Create one `ChatGoogleGenerativeAI` client in `main()` with your project ID in `project`, `vertexai=True` and an available Gemini model.

    **Expected result** — Both calls use one Gemini client configured for Vertex AI and your project.

12. Gemini can return a complete answer even when `reply.usage_metadata` is `None`.

    👉 **Action** — Call `ask` twice in `main()` with the same client and `sample.txt`. Use these questions in order.

    - `How many GPUs did the team use for English-to-French training?`
    - `Which GPU model did the team use for English-to-French training?`

    Always print each answer. If its usage metadata includes `total_tokens`, print that count too. If the count is missing, you may omit it or print a message like `Token usage unavailable`.

    For example, if the first reply has no usage metadata, still show its answer and continue to the second question. If the second reply reports 527 tokens, show its answer and 527.

    **Expected result** — Both answers appear in order. Available token counts appear with the corresponding answers. A missing count never prevents the second answer.

13. A confident answer can still be unsupported.

    👉 **Action** — Run your program and compare the replies with the [abstract](https://arxiv.org/abs/1706.03762). This sends the abstract and questions to Vertex AI in two requests that may incur charges on your Google Cloud project. Look for the count of eight GPUs. If Gemini names a GPU model, can you find that name in the abstract?

    ```sh
    uv run --locked python src/exercise/exercise_1/solution.py --live
    ```

    **Expected result** — You can compare two replies with the source. The abstract reports eight GPUs and leaves out the model name.

When you're ready, run this from the project root to check your work.

```sh
uv run --locked python -m pytest -qx --tb=short --show-capture=no src/exercise/exercise_1
```
````

## 6. Author only · Verify the skills

Write the brief first. Before handing over a new or revised exercise, **check the README and tests in both directions**. Keep this review in your working notes.

1. **README to tests.** For each required behavior, identify the check that would catch a mistake. Keep personal observations about a live response separate from graded outcomes.
2. **Tests to README.** For every assertion, parameterized case, expected exception and fixture that can reject a submission, find the exact sentence that tells the learner what to do in that situation. A matching topic or step number alone is insufficient.
3. **Resolve gaps before delivery.** If a meaningful case is missing, add the condition and expected outcome to the relevant step. If a check enforces an incidental choice, revise it to accept every valid approach. Keep challenging cases and vary the data freely within the documented rules.

For example, “Show any usage details returned” leaves open whether the program can stop when metadata is absent. Step 12 above explicitly requires both answers and the second count in that situation. The check must accept both a silent omission and a fallback message. Requiring a particular message or a `try/except` block would introduce a hidden requirement.

### Test the feature

1. **Exercise the real concept.** Use actual LangChain messages, templates, tools, retrievers, graphs and checkpoints wherever relevant. A mock of the API being learned can hide the very mistake the exercise should catch.
2. **Check the runnable path.** For a live exercise, verify that the learner's entry point configures the intended client, calls their reusable function with the requested inputs and displays the relevant result. Check that importing the module or omitting `--live` sends no request. Intercept outbound traffic during verification.
3. **Use test doubles selectively.** Keep the real client and substitute the external response at the transport boundary when practical. Use a recorded response, a small fake or the shared `scripted_model` fixture for precise cases such as timeouts or multipart replies. Never require learners to build mocks for ordinary practice.
4. **Test behavior beyond the example.** Vary one input at a time. Use a different paper, another question or a changed dependency. Verify the result, relevant call counts, message order, metadata, state changes and absence of unwanted side effects. Include realistic failure cases.
5. **Separate observations from pass criteria.** Verify stable facts such as which evidence was sent, which tool ran or whether citations point to real passages. Let learners assess the model's variable wording against the source. Never grade an exact live answer or claim an offline check proves that a provider was contacted.
6. **Keep checks reproducible.** Use the shared `solution` fixture in [conftest.py](../../../src/exercise/conftest.py) for offline checks. Use temporary files and isolated state. Avoid source inspection, implementation-specific assertions and reliance on other exercises. Failure messages should identify the missing behavior without revealing the fix.

For Gemini verification, check that the client selects Vertex AI and uses the configured project. Accept the learner's project ID without tying tests to a specific account. Isolate credential discovery and refresh with test credentials before loading the learner's code. Intercept inference requests locally. Run the suite with API keys unset and without a local Google login. Reject code that requires a key to start. Keep checks for response token counts when the exercise covers usage metadata.

For local AWS verification, run the actual integration against approved local endpoints with dummy credentials, isolated resources, bounded readiness checks and cleanup on failure. A missing required service should fail clearly. Never fall back to a cloud account.

## 7. Author only · Explain every failed check

**A beginner must be able to act on the first failure without reading logs, a traceback or the test source.** Write a short message for each failure path, including setup errors. Use the step numbers and names from the exercise's own README.

1. **Identify the step and case.** Name the exercise, README step, learner function or file, and the input or situation that triggered the failure.
2. **Compare expected and observed behavior.** Say what should have happened and what actually happened. Use the observed count, type or exception when helpful. Show whitespace explicitly, such as `" \t"`, and distinguish it from an empty string.
3. **Explain the consequence.** Connect the mistake to the researcher's experience in one short sentence.
4. **Point to one next check.** Use 👉 to direct the learner to the decision or API concept to revisit. Leave the implementation to them.

### Example feedback for the sample README

```text
Exercise 001 · Step 4 · ask() · The abstract contained only spaces and a tab.
Expected ValueError before any model call. Instead, ask() called the model once.
The researcher could pay for a request with no evidence.
👉 Check how you decide whether the abstract contains any readable text.
```

```text
Exercise 001 · Step 10 · main() · Starting Gemini with a project and ADC available.
Expected a Vertex AI request. The demo stopped to ask for an API key.
The extra key check prevents the researcher from using their Google Cloud login.
👉 Check what main() requires before it creates the Vertex AI client.
```

### Make the message visible in pytest

- Use descriptive test names and readable parameter IDs. Give each distinct failure its own explanation. Check the return type and shape before unpacking or indexing a result.
- For anticipated failures, use `pytest.fail(message, pytrace=False)` so the explanation appears directly in the terminal. Put the essential facts in the failure message itself. The standard command hides captured output.
- Handle missing files, missing functions, wrong arguments, unexpected calls and missing or wrong exceptions at the point where the case is known. For example, when a blank input reaches a model, report which input was blank and how many calls occurred. A generic `Unexpected model call #1` leaves the learner guessing.
- Diagnose only what the check observed. A blocked socket alone doesn't identify the provider. If the cause is uncertain, describe the operation that failed, the exception type and the next thing to inspect. Distinguish a broken test fixture or unavailable service from a learner mistake. Preserve unexpected errors for debugging and never turn a failure into a pass or skip.
- Keep values short and safe. Use counts, types and small public examples. Omit credentials, authorization headers, private documents and full provider responses.

## 8. Author only · Verify before handing over

- Read the README alone. Check the four headings in order, reason-first steps, highlighted actions, practice command, expected observation and final check command.
- Read only “Your task,” including its commands. For each step, identify the action, where to do it and what result shows that it worked. Check that every required value and expected result is available in place, without scrolling back for a rule, example or instruction.
- Read the lesson before the tasks. In five minutes, could a beginner explain the concept and answer the quick check from the example alone? Check that any diagram agrees with the example and that the lesson leaves the coding decisions open.
- Read “Why it matters” on its own. Check that the two scenarios use the same task and starting data. A learner should be able to point to what changes between them, what the researcher sees in each and why the difference matters.
- In a disposable copy, verify the practice command with a correct implementation. For an external service, verify the request path without spending money by default. Report a live result only if a real request ran.
- Run `uv run --locked python -m pytest -qx --tb=short --show-capture=no src/exercise/exercise_N` from the repository root with the actual number. Confirm missing and incomplete submissions fail clearly and a correct implementation passes.
- Try at least two plausible broken implementations, including one that passes the simple example. Confirm each fails for the intended reason. For a live exercise, include a hard-coded demo that bypasses the required API.
- For each edge case, read the relevant step before looking at the failure. Can you predict the expected result and what runs next? If two reasonable readings lead to different grades, clarify the step and rerun the checks. When the README offers alternatives, verify that each one passes.
- Read only the feedback shown by the documented command for each broken submission. Can you identify the step, the failing case, the expected and actual behavior, why it matters and what to inspect next? Revise vague messages and rerun. Check individual cases separately when `-x` stops at an earlier failure.
- Run collection across `src/exercise` to catch naming conflicts. Leave no solution, secrets or temporary resources behind. Point the learner to the README.
- **Leave the checklist unchanged when generating.** Only mark the ID complete after the learner's implementation passes the required checks, or on their explicit direction. Record any live behavior that remains unverified.
