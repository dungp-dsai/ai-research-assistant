# 009 · Connect LangChain steps with Runnable and LCEL

## 5-minute lesson

Suppose the research assistant receives an abstract and the question “How many people joined?” It needs to fill a chat prompt, send the messages to a model, and extract the reply text.

A **Runnable** is a LangChain object that takes an input and returns an output. A chat template takes a dictionary of field values and returns a filled prompt. A chat model receives the prompt and returns a message. A string parser reads the message and returns text.

`prompt | model | parser` connects those three steps. LangChain calls this way of composing steps the **LangChain Expression Language**, or **LCEL**. When you call `invoke()` on the chain with one request, each step passes its result to the next. The full chain returns the parser's result. [LangChain Runnable reference](https://reference.langchain.com/python/langchain-core/runnables/base/Runnable)

**Quick check** — What does the full chain return if the model step returns an `AIMessage` with the text “24 volunteers”?

**Answer** — It returns the string `"24 volunteers"`. The last step extracts the text from the message.

## What you'll practice

Build one chain and run it with `invoke()` for a single paper and `batch()` for two papers. It runs locally. A Python function stands in for the model and echoes the filled request so you can see what went through the chain.

## Why it matters

You can handle a request like `{"abstract": "The study enrolled 24 volunteers.", "question": "How many people joined?"}` by calling the prompt, model, and parser on separate lines. That works well when you want to inspect each result as it comes back.

Use LCEL when those steps form a workflow you want to call as one unit. The same dictionary goes into the chain, and the same reply text comes out. Later, you can pass a list of requests to its `batch()` method and get one result per input in the same order. [Runnable composition and batch](https://reference.langchain.com/python/langchain-core/runnables/base/Runnable)

## Your task

**What you’ll write** in `src/exercise/exercise_9/solution.py`

- `build_chain()` joins a chat prompt, a model step, and a string parser.
- `preview_reply()` turns the filled request into a local reply.
- `main()` runs one request and then a batch of two requests.

Type the Python blocks in order into the same file. The program uses fictional abstracts and runs locally.

1. **Import the message and chain components**

   **Why this step** — We need a template, a local model step, and a parser that LangChain can connect.

   👉 **Action** — Create `src/exercise/exercise_9/solution.py` and type this at the top.

   ```python
   from langchain.messages import AIMessage
   from langchain_core.output_parsers import StrOutputParser
   from langchain_core.prompts import ChatPromptTemplate
   from langchain_core.runnables import RunnableLambda
   ```

   **How it works** — `ChatPromptTemplate` fills in messages. `RunnableLambda` wraps a Python function so it can be a chain step. The local function returns an `AIMessage`, and `StrOutputParser` extracts the message's text. [ChatPromptTemplate](https://reference.langchain.com/python/langchain-core/prompts/chat/ChatPromptTemplate), [RunnableLambda](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableLambda), [AI messages](https://docs.langchain.com/oss/python/langchain/messages#ai-message), [StrOutputParser](https://reference.langchain.com/python/langchain-core/output_parsers/string/StrOutputParser)

   **Expected result** — All four names are available in the file.

2. **Build the chain**

   **Why this step** — The research assistant can reuse the same message format and parsing step for every paper.

   👉 **Action** — In `solution.py`, add this below the imports.

   ```python
   def build_chain(model):
       prompt = ChatPromptTemplate([
           ("system", "Answer the question using only the abstract."),
           ("human", "Abstract: {abstract}\nQuestion: {question}"),
       ])
       return prompt | model | StrOutputParser()
   ```

   **How it works** — `model` is the Runnable supplied by the caller. The first `|` connects the template to that model step, and the second connects the model's reply to the parser. The returned chain takes `abstract` and `question` and returns a string. When either key is missing, the template raises `KeyError` before the model step runs. [Runnable composition](https://reference.langchain.com/python/langchain-core/runnables/base/Runnable), [Chat template inputs](https://reference.langchain.com/python/langchain-core/prompts/chat/ChatPromptTemplate)

   **Expected result** — `build_chain()` returns a Runnable you can invoke later. The model step runs when you supply a request.

3. **Write the local model stand-in**

   **Why this step** — Echoing the filled request lets you inspect the chain with predictable output.

   👉 **Action** — In `solution.py`, add this below `build_chain()`.

   ```python
   def preview_reply(prompt_value):
       messages = prompt_value.to_messages()
       request = messages[-1].content
       return AIMessage(content=f"Preview of request:\n{request}")
   ```

   **How it works** — The template passes a filled chat prompt to this step. `to_messages()` returns the messages in order. The last message holds the current abstract and question. The function puts that text in an `AIMessage` so the next step can parse it as a reply. [ChatPromptValue.to_messages](https://reference.langchain.com/python/langchain-core/prompt_values/ChatPromptValue/to_messages)

   **Expected result** — For a request about 24 volunteers, the preview reply shows the abstract and question you supplied.

4. **Run one request and then a batch**

   **Why this step** — Both calls use the same chain, so you can see how the input and output shapes change.

   👉 **Action** — In `solution.py`, add this below `preview_reply()`. Start `def main()` and the final `if` at the left edge.

   ```python
   def main():
       chain = build_chain(RunnableLambda(preview_reply))
       first = {
           "abstract": "The study enrolled 24 volunteers.",
           "question": "How many people joined?",
       }
       second = {
           "abstract": "The follow-up lasted six weeks.",
           "question": "How long was the follow-up?",
       }

       print("Single request")
       print(chain.invoke(first))

       print("\nBatch of two requests")
       for reply in chain.batch([first, second]):
           print(reply)


   if __name__ == "__main__":
       main()
   ```

   **How it works** — `RunnableLambda(preview_reply)` makes your local function usable as the model step. `invoke(first)` returns one string. `batch([first, second])` returns a list of strings in input order. The final `if` runs the demo when you execute the file. [RunnableLambda](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableLambda), [Runnable methods](https://reference.langchain.com/python/langchain-core/runnables/base/Runnable)

   **Expected result** — The demo previews the first request on its own, then both requests in order. Importing the file is quiet.

5. **Run the example**

   **Why this step** — The preview lets you check that each request reaches the model step with its own abstract and question.

   👉 **Action** — From the repository root, run this command.

   ```sh
   uv run --locked python src/exercise/exercise_9/solution.py
   ```

   **How it works** — The script runs the local chain with the project's locked dependencies.

   **Expected result** — The output shows one request followed by two batch results.

   ```text
   Single request
   Preview of request:
   Abstract: The study enrolled 24 volunteers.
   Question: How many people joined?

   Batch of two requests
   Preview of request:
   Abstract: The study enrolled 24 volunteers.
   Question: How many people joined?
   Preview of request:
   Abstract: The follow-up lasted six weeks.
   Question: How long was the follow-up?
   ```

6. **Run the tests**

   **Why this step** — The checks use new requests and a different local model step to verify that the chain passes data through each component.

   👉 **Action** — From the repository root, run this command.

   ```sh
   uv run --locked python -m pytest -qx --tb=short --show-capture=no src/exercise/exercise_9
   ```

   **How it works** — pytest stops at the first failure. The failure names the step and shows which result to review.

   **Expected result** — The summary reports `6 passed`.
