# How to generate the next exercise

**Start with what the learner should experience.** They should use the real API, see what happens, change one input and understand the difference. Pytest verifies their work afterward. The learner should be able to follow the README without opening a test file.

## 1. Choose the topic and the experience

1. **Read [langchain_learning_plan.md](langchain_learning_plan.md) first.** Select the first unchecked numbered row in file order unless the learner requests a specific exercise. Keep its ID and topic. Check the surrounding rows for prerequisites. If every row is checked, report completion.
2. Drop leading zeros in paths. For example, `005` becomes `5`. If the brief and tests already exist, point to the README unless the learner requests regeneration. Preserve learner code and progress.
3. Inspect the relevant project feature, `pyproject.toml`, lockfile and installed APIs. Check official docs for version-sensitive behavior. Pick one realistic problem the AI Research Assistant needs to solve.
4. Decide what the learner will **run, observe and compare** before designing the tests. Ask yourself, “If pytest disappeared, would this still teach the skill?”

## 2. Give the learner a real run

- **For model calls**, have the learner configure a real client, send a request through their own function and inspect the response. For example, ask Gemini a question the abstract answers, then ask for a fact it leaves out. Compare both replies with the abstract.
- **For local concepts**, use the real LangChain or LangGraph API directly. Render a prompt, search actual documents or run a graph and inspect its state. A prompt-formatting exercise can show the rendered messages without paying for inference.
- **For integrations**, use the actual SDK and the environment named in the roadmap. For local AWS exercises, use Floci and inspect the resulting objects, jobs or events. Say which behavior is emulated. Keep cloud endpoints out of local exercises.
- **For data**, prefer a short public paper, a project document or an input the learner chooses. Supply a usable sample or a clear way to obtain it. Label fictional examples. Check that a fresh checkout has everything the instructions assume.
- **For live services**, state the provider, required settings, approximate number of calls, what data leaves the machine and whether usage may cost money. Keep secrets out of source, prompts and output. Use the project's existing provider setup when possible. For the [Gemini Developer API](https://docs.langchain.com/oss/python/integrations/chat/google_generative_ai), `GOOGLE_API_KEY` can supply the key.
- **Make live requests deliberate.** Give the learner an explicit run command. Importing the module or running the standard checks must never spend money. If credentials are missing, explain what to configure. Never silently substitute a canned answer or claim a live call succeeded.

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

Use the checklist ID and a short title. Then use **exactly these three headings in order**. Write directly to the learner in plain language. Keep it short.

### What you'll practice

Name the concept and explain it in one or two sentences. Describe what the learner will be able to see or do after running their code.

### Why it matters

Tell a two- or three-sentence story about a researcher. Give an actual question or input, explain what could go wrong and show how this skill helps.

### Your task

**Start each numbered step with a reason. Follow it with one highlighted action.**

- Give one short reason in everyday words. Explain the user need, the purpose of a file or function, or the consequence of getting something wrong.
- Leave a blank line, align the action with the first word of the numbered step and start it with 👉. **Bold the action verb and its object.** Use backticks for exact paths, names and exceptions.
- Start with **Create the file** and its exact path, then **Create a function called** and its signature. Give each additional file, function or class its own step. Explain where each argument comes from, what to return and how to handle relevant failures.
- Make the learner responsible for the API skill in the roadmap. If the skill is chat model invocation, include creating a real model and calling it. Avoid instructions like “The tests give you a model.” Explain how the learner's own program supplies that model.
- Include a runnable example with a concrete input, one change to try and a specific observation. Ask the learner to notice something meaningful, such as whether both questions received the same evidence or which node ran after a decision.
- State the required public API or object when it is the learning goal. Leave imports, method sequences, algorithms, pseudocode and solution snippets out of the brief.

Put the practice command in the relevant step. For a local script, use `uv run --locked python src/exercise/exercise_N/solution.py`. For a paid or external request, add `--live` and describe what that flag does. Give any necessary setup before that command.

Finish with “When you're ready, run this from the project root to check your work.” Follow it with the single pytest command shown below, using the actual folder number. This is the only place the learner needs to see pytest. Keep mocks, fixtures, grading and test design out of the README.

## 5. Example of a learner-facing README

Use this example for tone and structure. Choose inputs and observations that fit the selected topic.

````markdown
# 001 · Ask a chat model about a paper

## What you'll practice

You'll send a research question to Gemini through LangChain. You'll see the answer text and the extra information that comes back with it, such as token usage.

## Why it matters

A researcher wants to know how many GPUs a team used for training and which kind they used. The abstract answers only one question. Comparing both replies with the abstract helps you spot details the assistant added from elsewhere.

## Your task

1. The assistant needs a place for the code that answers questions about one paper.

   👉 **Create the file** `src/exercise/exercise_1/solution.py`.

2. Researchers may ask the same question about different papers.

   👉 **Create a function called** `ask(model, abstract_path, question)`. It receives a chat model, a `pathlib.Path` to the abstract and a question string.

3. A researcher might replace the paper but keep the same filename.

   👉 **Read the current UTF-8 file** every time. If it is missing, let `FileNotFoundError` reach the caller before contacting the model.

4. A blank file or question would waste a model call.

   👉 **Raise `ValueError`** before calling the model if either input is empty or contains only whitespace.

5. Earlier questions could influence the answer to a new one.

   👉 **Call the supplied model once** with one plain string containing the current abstract and question once each, unchanged. Leave out previous requests and replies.

6. A second request after a timeout could cost money.

   👉 **Let the original `TimeoutError` reach the caller** without retrying.

7. The researcher wants to read the answer, while the assistant needs the full reply to track usage.

   👉 **Return `(reply, text)`**. Keep the original LangChain `AIMessage` as `reply`. Include all visible text in order in `text`, leaving out images and metadata.

8. You need a way to try your function without sending requests whenever another file imports it.

   👉 **Create a function called `main()`** that runs your example only when you start the script with `--live`.

9. Your program needs a real model to answer the questions.

   👉 **Create a `ChatGoogleGenerativeAI` model** in `main()`. Choose an available Gemini model and set `GOOGLE_API_KEY` in your environment. Keep the key private. If it's missing, tell the user what to set.

10. You need the same source for both questions.

    👉 **Save the abstract** of [Attention Is All You Need](https://arxiv.org/abs/1706.03762) in `src/exercise/exercise_1/sample.txt`. Copy only the abstract.

11. The abstract gives the GPU count but leaves out the model name.

    👉 **Try `ask` twice** in `main()` with that model and file. Ask “How many GPUs did the team use for English-to-French training?” and “Which GPU model did they use?” Show each answer and any usage details returned.

12. A confident answer can still be unsupported.

    👉 **Run your program and compare the replies** with the [abstract](https://arxiv.org/abs/1706.03762). This sends the abstract and questions to Google in two requests that may incur charges. Look for the count of eight GPUs. If Gemini names a GPU model, can you find that name in the abstract?

    ```sh
    uv run --locked python src/exercise/exercise_1/solution.py --live
    ```

When you're ready, run this from the project root to check your work.

```sh
uv run --locked python -m pytest -qx src/exercise/exercise_1
```
````

## 6. Author only · Verify the skills

Write the brief first. Map each required action to observable evidence. Every check must correspond to a stated requirement. Keep the learner's API, data and workflow natural even when that makes verification more work.

1. **Exercise the real concept.** Use actual LangChain messages, templates, tools, retrievers, graphs and checkpoints wherever relevant. A mock of the API being learned can hide the very mistake the exercise should catch.
2. **Check the runnable path.** For a live exercise, verify that the learner's entry point configures the intended client, calls their reusable function with the requested inputs and displays the relevant result. Check that importing the module or omitting `--live` sends no request. Intercept outbound traffic during verification.
3. **Use test doubles selectively.** Keep the real client and substitute the external response at the transport boundary when practical. Use a recorded response, a small fake or the shared `scripted_model` fixture for precise cases such as timeouts or multipart replies. Never require learners to build mocks for ordinary practice.
4. **Test behavior beyond the example.** Vary one input at a time. Use a different paper, another question or a changed dependency. Verify the result, relevant call counts, message order, metadata, state changes and absence of unwanted side effects. Include realistic failure cases.
5. **Separate observations from pass criteria.** Verify stable facts such as which evidence was sent, which tool ran or whether citations point to real passages. Let learners assess the model's variable wording against the source. Never grade an exact live answer or claim an offline check proves that a provider was contacted.
6. **Keep checks reproducible.** Use the shared `solution` fixture in [conftest.py](src/exercise/conftest.py) for offline checks. Use temporary files and isolated state. Avoid source inspection, implementation-specific assertions and reliance on other exercises. Failure messages should identify the missing behavior without revealing the fix.

For local AWS verification, run the actual integration against approved local endpoints with dummy credentials, isolated resources, bounded readiness checks and cleanup on failure. A missing required service should fail clearly. Never fall back to a cloud account.

## 7. Author only · Verify before handing over

- Read the README alone. Check the three headings, reason-first steps, highlighted actions, practice command, expected observation and final check command.
- In a disposable copy, verify the practice command with a correct implementation. For an external service, verify the request path without spending money by default. Report a live result only if a real request ran.
- Run `uv run --locked python -m pytest -qx src/exercise/exercise_N` from the repository root with the actual number. Confirm missing and incomplete submissions fail clearly and a correct implementation passes.
- Try at least two plausible broken implementations, including one that passes the simple example. Confirm each fails for the intended reason. For a live exercise, include a hard-coded demo that bypasses the required API.
- Run collection across `src/exercise` to catch naming conflicts. Leave no solution, secrets or temporary resources behind. Point the learner to the README.
- **Leave the checklist unchanged when generating.** Only mark the ID complete after the learner's implementation passes the required checks, or on their explicit direction. Record any live behavior that remains unverified.
