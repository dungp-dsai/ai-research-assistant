---
name: generate-exercise
description: Create or revise a numbered AI Research Assistant roadmap exercise under src/exercise as a step-by-step tutorial with complete code to type, explanations of the APIs, and final pytest checks.
---

# Generate an exercise

Teach LangChain and LangGraph by having the learner type working code. **Someone who reads only “Your task” must be able to follow each step in order, type exactly what is shown, and pass the final checks.** Explain why each step belongs and how the API works as the learner uses it.

## 1. Pick the exercise

1. Read [the roadmap](../../../langchain_learning_plan.md) first. Use the number the user asked for, or pick the first unchecked row. Keep its number and topic. Check the previous exercise for what the learner already knows. If all rows are checked and no number was requested, report that the roadmap is complete.
2. Use a folder without leading zeros. Exercise `005` lives in `src/exercise/exercise_5/`. If the exercise already exists, link to its README unless the user asks for a revision. Before revising, read its README, tests and learner files.
3. Check the relevant project code, `pyproject.toml`, `uv.lock` and installed versions. Identify the classes, methods and concepts in the roadmap row. Give each one an example and a step where the learner uses it.
4. **Verify every API against its provider’s current official documentation.** Do this before writing or revising any tutorial, even for familiar APIs.

   - Open the latest stable guide and API reference online for the language and service in use. For integrations, check both the library’s integration guide and the service provider’s docs.
   - Teach the provider’s recommended approach for this use case. Verify imports, setup, arguments and return values. Check for deprecations and follow migration guidance. If the provider lists several supported approaches without a preference, explain why you chose one.
   - Compare the guidance with the project’s locked versions. If the latest approach needs a newer release, consult the versioned docs or release notes, teach the supported approach that works here and explain the difference briefly.
   - Link the exact official page in **How it works** when the API first appears. If you cannot verify a point, flag it in the handover and qualify any affected claims.

5. Generate only `README.md` and `test_exercise_N.py` in the exercise folder. Put the complete implementation in the README's numbered steps. The learner types it into `solution.py`. Preserve existing learner files and progress. Mark the roadmap item complete only after the learner's own work passes or on explicit request.

## 2. Write the README

Use the roadmap number and a short title. Use the four headings below, in order. Write to someone who can read a little Python and is seeing this idea for the first time. Use short sentences and everyday words. Show the thing before naming it. If a term matters, explain it where it first appears. For example, “a command you type in the terminal” is clearer than “CLI.” Use an abbreviation only when it helps the learner read code or docs.

### 5-minute lesson

Introduce the idea with a small research assistant example. Show a concrete input, what the API does with it, and the result. Link to the official reference. Keep this section short. Label any separate example as a demonstration so the learner knows which code belongs in their file. All code needed for the exercise goes in “Your task.”

End with **Quick check**. Change one value, ask what will happen, and give the answer and reason on the next line.

### What you'll practice

In one or two sentences, say what the learner will make, where they will run it, and what they will see. Say up front whether it runs locally or contacts a real service. If a local helper stands in for a service, name it and explain its job.

### Why it matters

Show the same small task two ways. Start with the simplest approach the learner already knows. Then show the new tool and the concrete thing it adds. Use the same input in both cases so the difference is easy to spot. Name the point at which you would choose the new tool. If the simpler approach already works well, say so and show one real follow-on task where the new tool helps. Explain that follow-on task in everyday words too.

For example, a Python list already holds a system message and a human message. A `ChatPromptTemplate` can take the paper and question as named inputs and serve as the first step in a LangChain chain. Show the chain filling in the messages and handing them to the model. Sharing a function between two callers also works, so sharing alone is no reason to switch. Keep claims about chat model replies to possible examples.

### Your task

Start with **What you’ll write**. Name the file, the functions or helpers, and the job of each. State whether the program runs locally or calls a service. Choose one clear path from an empty file to a working program.

Give each numbered step a short action title. Keep these parts together under it.

- **Why this step** — Explain the need in one concrete sentence. Connect it to what the learner just built or what the next step needs.
- 👉 **Action** — Say exactly where to type. Give the file path and placement, such as “Append this below `build_prompt()` in `solution.py`.” For a terminal command, name the working directory.
- Put the complete code for this step directly under the action in a fenced block with the correct language and indentation. Use `sh` for terminal commands and `text` for output. Keep output separate from code.
- **How it works** — Explain each new API where it first appears. Name the object receiving the call, what the arguments mean, what comes back, and how the next line uses it. Point out behavior Python or the library handles automatically in the step where it happens.
- **Expected result** — Give one specific sign of success. A definition may simply make a function available. For a command, show the relevant output and explain what to notice.

Build the file in reading order. Start with its exact path and imports. Prefer appending one complete function or class at a time. Show every helper, sample value, call, error handler and the script entry point. Keep the code free of skipped lines, unfinished functions and TODOs. Include exact contents or setup commands for any additional files. Explain how to supply user-specific settings before use and keep secrets out of examples.

For example, two consecutive steps in a local tutorial could look like this.

1. **Make a template for the reviewer's name**

   **Why this step** — We want to change the reviewer's name while keeping the same greeting rule.

   👉 **Action** — Create `src/exercise/exercise_5/solution.py` and type this at the top.

   ```python
   from langchain_core.prompts import ChatPromptTemplate


   def build_prompt():
       return ChatPromptTemplate([
           ("system", "Greet the reviewer by name."),
           ("human", "Reviewer: {name}"),
       ])
   ```

   **How it works** — The import gives us LangChain's `ChatPromptTemplate` class. It takes a list of pairs. Each pair gives a role and its text. The system message holds the rule. The human message has a slot called `{name}` that you’ll fill next. [LangChain chat template reference](https://reference.langchain.com/python/langchain-core/prompts/chat/ChatPromptTemplate)

   **Expected result** — `build_prompt()` returns a template that expects one input called `name`.

2. **Fill in the name**

   **Why this step** — We want to see which message gets the name before sending anything to a model.

   👉 **Action** — Append this below `build_prompt()` in `solution.py`, starting at the left edge.

   ```python
   if __name__ == "__main__":
       prompt = build_prompt()
       messages = prompt.format_messages(name="Mina")
       for message in messages:
           print(message.type, message.content)
   ```

   **How it works** — The first line runs the preview when you start the script. `format_messages` fills `{name}` with `Mina` and returns a list. The loop prints each message's role and text. [LangChain `format_messages` reference](https://reference.langchain.com/python/langchain-core/prompts/chat/ChatPromptTemplate/format_messages)

   **Expected result** — When you run the file, the human message reads `human Reviewer: Mina`. The system message still contains the greeting rule.

Finish the tutorial with a numbered run step and a final numbered test step. Use the actual folder number in both commands. Keep the example in `solution.py` and have it call the functions the learner just typed. For a comparison, put both inputs in the code so one run shows the difference.

- Run from the project root with `uv run --locked python src/exercise/exercise_N/solution.py`. For live calls add `--live` and explain what it sends. Show what the learner should see.
- Give the pytest command below once, in the final step. Explain that the checks confirm the behavior they just built. Show the passing summary from verification and how to use the step number in a failure to find the code to review.

```sh
uv run --locked python -m pytest -qx --tb=short --show-capture=no src/exercise/exercise_N
```

## 3. Pick the right kind of run

- **Local idea.** Let the learner see the actual result. Render a prompt, search documents, or run a graph. Prefer a short real sample or label a made-up one. Check that a fresh checkout has the files it needs or tell the learner where to get them.
- **Live model call.** The learner creates the client and calls it through their own function. Say which service they will use, what they need to set up, what data leaves the machine, how many calls to expect, and whether those calls may cost money. Require `--live` before sending anything. Imports and standard checks make zero paid calls. Keep secrets out of code, prompts and logs. If setup is missing, describe what to configure.
- **Gemini.** Use Vertex AI with the learner's Google Cloud project. For chat, use `ChatGoogleGenerativeAI` with `vertexai=True`, `project` set to the learner's project ID, and a Gemini model available to that project. Show `<your-project-id>` in examples. Use their existing Application Default Credentials (ADC), or give `gcloud auth application-default login` for first-time setup with an account that has Vertex AI access. The SDK handles credentials. Do not request keys or access tokens. [LangChain Gemini setup](https://docs.langchain.com/oss/python/integrations/chat/google_generative_ai) · [Google Cloud sign-in](https://cloud.google.com/docs/authentication/set-up-adc-local-dev-environment)
- **Local AWS.** Use the real SDK against Floci. Say what Floci imitates and what the learner can inspect. Keep requests on the approved local endpoints.

## 4. Write checks the learner can follow

Write the README first. Match each test to the numbered step that teaches and implements the behavior. Explain checked edge cases in that step, including what happens next. Cover each required behavior. Check observable results and accept equivalent implementations. Keep observations about a model's possible wording out of the pass criteria.

- Use the shared `solution` fixture in [conftest.py](../../../src/exercise/conftest.py) for offline checks. Use the real API being learned. Use temporary files and small test inputs. Check what the function or script does and accept different ways of doing it.
- Run the learner's example too. Check that it calls their function and shows the result. Try a changed input and the likely failure cases. Use a short fake response or `scripted_model` where you need a precise result, such as a timeout. Intercept requests at the service boundary when practical.
- For live examples, verify that importing and running without `--live` make no request. Intercept outbound requests and check the requested inputs and relevant output. For Gemini, use test credentials before importing, with API keys unset and no local login. Verify Vertex AI and the configured project. Check token counts if they are part of the lesson.
- For local AWS checks, use dummy credentials and isolated resources. Wait a bounded time for Floci and clean up resources on failure. If it is unavailable, show the problem and stop. Do not use a cloud fallback.

Make the first failure useful by itself. Include the exercise number, README step, file or function, input that caused the failure, expected and observed results, why the difference matters, and one thing to check next. Handle missing files or functions, wrong types and unexpected errors where you can give that context. Use `pytest.fail(message, pytrace=False)` for expected failure cases. Report what you observed and keep unexpected errors available for debugging. Show short values such as `""` or `" \t"`, and keep secrets and private text out.

```text
Exercise 001 · Step 4 · ask() · The question was " \t".
Expected ValueError and zero model calls. The model was called once.
A blank question can cost the researcher a request.
👉 Check how ask() spots a question made of spaces and tabs.
```

## 5. Try it before handing it over

1. Read only “Your task” as a beginner. Can you follow each step, explain why it matters and see exactly where to type? If a definition, value, import or command is missing, add it where the learner needs it.
2. In a disposable copy, start with an empty learner file. Assemble the program directly from the README code blocks in order, following the placement instructions exactly. Run the documented example and final tests on that program. If you need any edits to make it work, fix the tutorial and repeat from scratch. Verify any separate lesson example too. For live exercises, verify the request path offline and report a live result only if a real request ran.
3. Repeat the final checks with a missing file, an incomplete solution, and at least two realistic mistakes. Include one mistake that still passes the simple demo. For live exercises, include a demo that bypasses the required API. Read the first failure message on its own and make sure it tells the learner where to look. Check any alternatives the README allows.
4. Collect tests across `src/exercise` to catch naming conflicts. Leave no temporary solution or resources behind. Link the user to the README and report what you verified.
