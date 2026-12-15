# 007 · Parse replies and handle empty or malformed answers

## 5-minute lesson

Your research assistant asks how many volunteers joined a study. A chat model might return an `AIMessage` containing `Answer: 24 volunteers.` It could also return a blank message or omit the `Answer:` label.

An **output parser** turns a model reply into something the app can use. `StrOutputParser` extracts the reply's text as a Python string. Your app can then check the format it asked for. In this exercise, `Answer: 24 volunteers.` becomes `24 volunteers.`, and a blank reply produces an error the app can display. [LangChain string output parser](https://reference.langchain.com/python/langchain-core/output_parsers/string/StrOutputParser)

**Quick check** — If the reply changes to `Answer: Not stated.`, should the app treat it as an empty response?

**Answer** — No. `Not stated.` is a valid answer about what the paper reports. An empty response contains no usable reply text.

## What you'll practice

Extract text from LangChain messages, check a one-line answer format, and show what went wrong when a reply is empty or malformed. The program runs locally with sample replies you write in the file.

## Why it matters

In the few-shot exercise, you showed the model how to answer. If you display a reply such as `Answer: 24 volunteers.` directly, a human can read it. If the app needs to put the answer into a review table, it needs the value `24 volunteers.` and a way to flag replies that fail the agreed format.

`StrOutputParser` handles the text extraction, including replies whose text arrives in multiple blocks. The format check gives the rest of the app a clear place to handle unusable replies. It checks the shape of the answer. Verifying the number against the paper is a separate task.

## Your task

**What you’ll write** in `src/exercise/exercise_7/solution.py`

- `parse_answer()` extracts a usable answer from one reply or raises a clear error.
- `main()` tries four sample replies and prints one result per reply.

Type the Python blocks in order into the same file. The sample replies are local `AIMessage` objects.

1. **Import the message and parser classes**

   **Why this step** — We need realistic reply objects and a way to turn their text into a string.

   👉 **Action** — Create `src/exercise/exercise_7/solution.py` and type this at the top.

   ```python
   from langchain.messages import AIMessage
   from langchain_core.output_parsers import StrOutputParser
   ```

   **How it works** — `AIMessage` holds the content of a chat reply. `StrOutputParser` reads the text from that message. [LangChain AI messages](https://docs.langchain.com/oss/python/langchain/messages#ai-message), [StrOutputParser reference](https://reference.langchain.com/python/langchain-core/output_parsers/string/StrOutputParser)

   **Expected result** — Both classes are available to the rest of `solution.py`.

2. **Extract and check the answer**

   **Why this step** — The review table needs an answer value or a clear explanation of why it could not use the reply.

   👉 **Action** — In `solution.py`, add this below the imports.

   ```python
   def parse_answer(message):
       text = StrOutputParser().invoke(message).strip()
       if not text:
           raise ValueError("Empty response.")

       label, _, answer = text.partition(":")
       answer = answer.strip()
       if label != "Answer" or not answer or len(text.splitlines()) != 1:
           raise ValueError("Expected one line in the form 'Answer: <text>'.")

       return answer
   ```

   **How it works** — `invoke(message)` extracts the visible text as a string. It joins text blocks in order. `strip()` removes whitespace around the text. `partition(":")` splits at the first colon, so later colons stay in the answer. After removing surrounding whitespace, the reply must be one line with the exact label `Answer`, a colon, and a nonempty value. [StrOutputParser usage](https://reference.langchain.com/python/langchain-core/output_parsers/string/StrOutputParser), [Python string methods](https://docs.python.org/3/library/stdtypes.html#string-methods)

   **Expected result** — A reply like `Answer: Site: Toronto` returns `Site: Toronto`. Blank, whitespace-only, or non-text-only replies raise `ValueError("Empty response.")`. A wrong label, missing value, or extra line raises the format error. `Answer: Not stated.` returns `Not stated.`.

3. **Try four replies and keep going after an error**

   **Why this step** — A bad reply for one paper should leave the app free to process the next one.

   👉 **Action** — In `solution.py`, add this below `parse_answer()`. Start both `def main()` and the final `if` at the left edge.

   ```python
   def main():
       replies = [
           AIMessage(content="Answer: 24 volunteers."),
           AIMessage(content=" "),
           AIMessage(content="The study enrolled 24 volunteers."),
           AIMessage(content="Answer: Not stated."),
       ]

       for reply in replies:
           try:
               answer = parse_answer(reply)
           except ValueError as error:
               print(f"Cannot display answer: {error}")
           else:
               print(answer)


   if __name__ == "__main__":
       main()
   ```

   **How it works** — `AIMessage(content=...)` creates each sample reply. The loop calls your parser. If parsing raises `ValueError`, the `except` block prints the reason and the loop proceeds to the next reply. The final `if` starts the demo when you run the file and keeps imports quiet. [Creating AI messages](https://docs.langchain.com/oss/python/langchain/messages#ai-message), [Python exception handling](https://docs.python.org/3/tutorial/errors.html#handling-exceptions)

   **Expected result** — The demo prints a value for each valid reply and an error for each invalid reply. The last valid reply still prints after both errors.

4. **Run the preview**

   **Why this step** — The output shows which replies the app can display and why each rejected reply failed.

   👉 **Action** — From the repository root, run this command.

   ```sh
   uv run --locked python src/exercise/exercise_7/solution.py
   ```

   **How it works** — The script runs the four sample replies through `parse_answer()` using the project's locked dependencies.

   **Expected result** — The output is four lines.

   ```text
   24 volunteers.
   Cannot display answer: Empty response.
   Cannot display answer: Expected one line in the form 'Answer: <text>'.
   Not stated.
   ```

5. **Run the tests**

   **Why this step** — The checks try replies with new text, multiple text blocks, and formatting errors.

   👉 **Action** — From the repository root, run this command.

   ```sh
   uv run --locked python -m pytest -qx --tb=short --show-capture=no src/exercise/exercise_7
   ```

   **How it works** — pytest stops at the first failure. Use the step number and sample input in the failure message to find the code to review.

   **Expected result** — The summary reports `10 passed`.
