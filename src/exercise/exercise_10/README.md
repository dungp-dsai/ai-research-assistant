# 010 · Validate before inference with RunnableSequence

## 5-minute lesson

A researcher pastes the abstract “The study enrolled 24 volunteers.” and types “How many people joined?” The assistant checks that both fields contain text, fills a chat prompt, asks the model for a reply, and extracts the reply text. Asking the model to generate a reply is called **inference**.

A **sequence** passes the result of each step to the next. In LangChain, the chain you made with `|` in Exercise 009 is a `RunnableSequence`. You can also name the class directly to show the order: `RunnableSequence(check_request, prompt, model, parser)`. Here, `check_request` is a Runnable that either hands a clean request to the prompt or raises an error. [LangChain RunnableSequence reference](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableSequence)

**Quick check** — What happens if the researcher changes the question to two spaces?

**Answer** — The check raises an error before the sequence reaches the prompt, model, or parser.

## What you'll practice

Build and run a local sequence from the terminal with a fictional abstract. A helper called `preview_reply()` stands in for the chat model and echoes the request it receives, so you can see a clean request reach that step and a blank question get rejected.

## Why it matters

Take that same abstract with a question of `"  How many people joined?  "`. With separate calls, you check and trim the two fields, give the cleaned dictionary to the prompt, hand the filled prompt to the model, and give the reply to the parser. Those four calls work well in one short script.

Put the same four steps in a `RunnableSequence` and the caller supplies the original dictionary once. The sequence passes the cleaned question “How many people joined?” to the prompt and returns the parsed reply. Use this when another part of the assistant needs the whole workflow as a single Runnable. For example, a later lesson can give a list of paper requests to the chain's `batch()` method and run the same validation and inference steps for each paper. [LangChain RunnableSequence reference](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableSequence)

## Your task

**What you’ll write** in `src/exercise/exercise_10/solution.py`

- `validate_request()` checks and trims an abstract and a question.
- `build_chain()` puts validation, prompt filling, the supplied model, and text extraction in order.
- `preview_reply()` returns a local reply that shows the request it received.
- `main()` runs one valid request and one with a blank question.

Start with an empty file and type the Python blocks in order. The example runs locally with the model stand-in.

1. **Import the chain components**

   **Why this step** — We need the chat components from Exercise 009 and a class that runs steps in order.

   👉 **Action** — Create `src/exercise/exercise_10/solution.py` and type this at the top.

   ~~~python
   from langchain.messages import AIMessage
   from langchain_core.output_parsers import StrOutputParser
   from langchain_core.prompts import ChatPromptTemplate
   from langchain_core.runnables import RunnableLambda, RunnableSequence
   ~~~

   **How it works** — `RunnableSequence` connects the steps, and `RunnableLambda` wraps a Python function so it can be one of those steps. `ChatPromptTemplate` prepares the messages. `AIMessage` represents a chat model reply, and `StrOutputParser` extracts its text. [RunnableSequence](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableSequence), [RunnableLambda](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableLambda), [ChatPromptTemplate](https://reference.langchain.com/python/langchain-core/prompts/chat/ChatPromptTemplate), [AI messages](https://docs.langchain.com/oss/python/langchain/messages#ai-message), [StrOutputParser](https://reference.langchain.com/python/langchain-core/output_parsers/string/StrOutputParser)

   **Expected result** — The file can import all five names with the project's locked dependencies.

2. **Check and trim the request**

   **Why this step** — The template needs an abstract and a question with text in each field.

   👉 **Action** — In `solution.py`, leave two blank lines below the imports, then add this function.

   ~~~python
   def validate_request(request):
       cleaned = {}
       for field in ("abstract", "question"):
           value = request.get(field)
           if not isinstance(value, str) or not value.strip():
               raise ValueError(f"{field} must be non-blank text.")
           cleaned[field] = value.strip()
       return cleaned
   ~~~

   **How it works** — The request is a dictionary. `request.get(field)` returns the field's value or `None` if the key is missing. `isinstance(value, str)` checks that the value is text. Python stops evaluating `or` when the first check already makes the condition true, so `.strip()` only runs on text. It removes whitespace from both ends, so an empty string or a string of spaces or tabs fails the check too. `ValueError` names the field that needs fixing. For valid input, the function returns a new dictionary with the two trimmed values. [Python dictionaries and strings](https://docs.python.org/3.12/library/stdtypes.html), [Python `isinstance`](https://docs.python.org/3.12/library/functions.html#isinstance), [Python ValueError](https://docs.python.org/3.12/library/exceptions.html#ValueError)

   **Expected result** — A question of `"  How many people joined?  "` becomes `"How many people joined?"`. A missing, blank, or non-text field raises `ValueError` with that field's name.

3. **Put validation first in the sequence**

   **Why this step** — The prompt and model should run only after both fields pass the check.

   👉 **Action** — In `solution.py`, leave two blank lines below `validate_request()`, then add this function.

   ~~~python
   def build_chain(model):
       prompt = ChatPromptTemplate([
           ("system", "Answer using only the abstract."),
           ("human", "Abstract: {abstract}\nQuestion: {question}"),
       ])
       return RunnableSequence(
           RunnableLambda(validate_request),
           prompt,
           model,
           StrOutputParser(),
       )
   ~~~

   **How it works** — `ChatPromptTemplate` takes role and text pairs. When the prompt receives the cleaned dictionary, it fills the named slots and returns a filled chat prompt. `model` is the Runnable supplied by the caller. It takes that prompt and returns a reply message. `StrOutputParser()` takes the message and returns its text. [ChatPromptTemplate](https://reference.langchain.com/python/langchain-core/prompts/chat/ChatPromptTemplate), [StrOutputParser](https://reference.langchain.com/python/langchain-core/output_parsers/string/StrOutputParser)

   `RunnableLambda(validate_request)` wraps your function so it can receive and return values inside the sequence. `RunnableSequence(...)` takes the four steps in execution order and returns the chain. Calling `chain.invoke(request)` starts at the first step and passes each result along automatically. If validation raises `ValueError`, the error goes back to the caller before any later step runs. LangChain commonly uses `|` to build sequences. Here the constructor makes all four positions visible in one list of arguments. [RunnableLambda](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableLambda), [RunnableSequence](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableSequence), [RunnableSequence.invoke](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableSequence/invoke)

   **Expected result** — `build_chain()` returns a `RunnableSequence`. A valid request reaches the supplied model once and yields reply text. An invalid request raises an error with zero model calls.

4. **Write the local model stand-in**

   **Why this step** — Echoing the filled request lets you see exactly what reached the model step.

   👉 **Action** — In `solution.py`, leave two blank lines below `build_chain()`, then add this function.

   ~~~python
   def preview_reply(prompt_value):
       messages = prompt_value.to_messages()
       request_text = messages[-1].content
       return AIMessage(content=f"Model received:\n{request_text}")
   ~~~

   **How it works** — The filled prompt's `.to_messages()` method takes no arguments and returns its messages in order. `messages[-1]` selects the human message, and its `.content` holds the filled abstract and question. `AIMessage(content=...)` puts the echo into the same kind of reply message the parser can read. [ChatPromptValue.to_messages](https://reference.langchain.com/python/langchain-core/prompt_values/ChatPromptValue/to_messages), [Message content](https://docs.langchain.com/oss/python/langchain/messages#message-content), [AI messages](https://docs.langchain.com/oss/python/langchain/messages#ai-message)

   **Expected result** — The returned `AIMessage` contains `Model received:` followed by the actual abstract and question from the human message.

5. **Try a valid request and a blank question**

   **Why this step** — Running both requests shows where the sequence stops when validation fails.

   👉 **Action** — In `solution.py`, leave two blank lines below `preview_reply()`, then add this code. Start `def main()` and the last `if` at the left edge.

   ~~~python
   def main():
       chain = build_chain(RunnableLambda(preview_reply))
       abstract = "The study enrolled 24 volunteers."
       requests = [
           {"abstract": abstract, "question": "  How many people joined?  "},
           {"abstract": abstract, "question": "  "},
       ]
       for request in requests:
           try:
               print(chain.invoke(request))
           except ValueError as error:
               print(f"Rejected: {error}")


   if __name__ == "__main__":
       main()
   ~~~

   **How it works** — `RunnableLambda(preview_reply)` adapts your helper into the model step. For each dictionary, `chain.invoke(request)` runs the same sequence. `print()` displays the returned string for the first request. For the second, `invoke()` raises the validator's error, and the `except` block prints the field to fix. Python sets `__name__` to `"__main__"` when you run the file as a script, so importing it just makes the functions available. [RunnableLambda](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableLambda), [RunnableSequence.invoke](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableSequence/invoke), [Python __main__](https://docs.python.org/3.12/library/__main__.html)

   **Expected result** — Both inputs use the chain. Only the valid input prints a model preview.

6. **Run the example**

   **Why this step** — The output lets you check both the trimmed question and the validation error.

   👉 **Action** — From the repository root, run this command.

   ~~~sh
   uv run --locked python src/exercise/exercise_10/solution.py
   ~~~

   **How it works** — `uv run` runs the script in the project's Python environment. `--locked` requires the dependency lockfile to be up to date. [uv project locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/#automatic-lock-and-sync)

   **Expected result** — The first question has no padding, and the last line names the field that needs fixing.

   ~~~text
   Model received:
   Abstract: The study enrolled 24 volunteers.
   Question: How many people joined?
   Rejected: question must be non-blank text.
   ~~~

7. **Run the tests**

   **Why this step** — The checks use new requests to confirm which inputs reach the model and what the sequence returns.

   👉 **Action** — From the repository root, run this command.

   ~~~sh
   uv run --locked python -m pytest -qx --tb=short --show-capture=no src/exercise/exercise_10
   ~~~

   **How it works** — pytest runs the offline checks for this exercise. `-q` keeps output brief and `-x` stops at the first failure. Use the step number in the failure to find the code to review. [pytest command-line flags](https://docs.pytest.org/en/stable/reference/reference.html#command-line-flags)

   **Expected result** — The summary reports `11 passed`.
