# 001 · Ask a question about a paper

## What you'll practice

You'll send a paper's abstract (its short summary) and a question to a LangChain chat model. You'll learn how to get the answer text while keeping the full reply, including details like how many tokens the model used.

## Why it matters

A researcher asks, “How many questions did each study use?” The first study used 200 questions and the second used 48. If the assistant keeps sending the first abstract, the researcher could get 200 twice.

## Your task

1. The assistant needs a place for the code that answers questions about one paper.

   👉 **Create the file** `src/exercise/exercise_1/solution.py`.

2. Researchers can change the model, the paper or the question each time.

   👉 **Create a function called** `ask(model, abstract_path, question)`. You receive a ready-to-use chat model, a `pathlib.Path` pointing to the abstract and a question string. You don't need an API key.

3. A researcher might replace the paper but keep the same filename.

   👉 **Read the UTF-8 file** at `abstract_path` on every call. If it's missing, let `FileNotFoundError` reach the caller without contacting the model.

4. A researcher might upload a blank file or leave the question empty.

   👉 **Raise `ValueError`** before calling the model if either input is empty or contains only whitespace.

5. Mixing papers or earlier questions into a request can change the answer.

   👉 **Send one plain string** to `model.invoke(input)` exactly once. Include the current abstract and question once each, exactly as written. Leave out previous requests and replies.

6. Retrying a slow request could charge the researcher twice.

   👉 **Let the original `TimeoutError` reach the caller** if the model times out. Don't retry the request.

7. The researcher needs the answer on screen, while the assistant needs the full reply to track usage.

   👉 **Return the tuple `(reply, text)`**. Keep `reply` as the original, unchanged LangChain `AIMessage`. For `text`, include all visible text in order, even when it arrives in several pieces. Leave out images and metadata.

When you're ready, run this from the project root to check your work.

```sh
uv run --locked python -m pytest -qx src/exercise/exercise_1
```
