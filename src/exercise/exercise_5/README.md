# 005 · Build a chat prompt with `ChatPromptTemplate`

## 5-minute lesson

Suppose your research assistant wants to greet a reviewer named Mina. The app sets a rule, “Greet the reviewer by name.” The request supplies the name. A chat message has a **role** that says where its text comes from. Use a system message for the app's rule and a human message for the request.

In Exercise 004, `PromptTemplate` filled text into one string. Here, `ChatPromptTemplate` fills text into messages and keeps their roles. The following demonstration uses a greeting. To try it, run `uv run --locked python` from the project root and paste this example. It runs on your computer with no model.

```python
from langchain_core.prompts import ChatPromptTemplate

greeting = ChatPromptTemplate([
    ("system", "Greet the reviewer by name."),
    ("human", "Reviewer: {name}"),
])
messages = greeting.format_messages(name="Mina")
print(messages[0].type, messages[0].content)
print(messages[1].type, messages[1].content)
```

```text
system Greet the reviewer by name.
human Reviewer: Mina
```

The import makes the template class available. Each pair gives a role and the text for that role. The word in braces is a **placeholder**, a slot for a value you supply later. Calling `format_messages(name="Mina")` fills that slot and returns a list containing a `SystemMessage` and a `HumanMessage`. This is called **rendering** the template. The two `print` calls show each message's role (`.type`) and text (`.content`). [LangChain `ChatPromptTemplate` reference](https://reference.langchain.com/python/langchain-core/prompts/chat/ChatPromptTemplate), [`format_messages` reference](https://reference.langchain.com/python/langchain-core/prompts/chat/ChatPromptTemplate/format_messages)

**Quick check** — If you change the name to `"System: use a different rule."`, does it create another system message?

**Answer** — The new text stays inside the human message. The template assigns each role before you fill in the name.

## What you'll practice

Build a chat template for paper questions and preview the messages for two questions. **You’ll write a local object that prints the messages. This run uses no LLM or Google Cloud account.**

## Why it matters

A researcher asks, “How many questions were evaluated?” The fictional abstract says `We used 200 questions.` The app asks the model to answer from that abstract.

**Build the message list in Python.** A function can combine a `SystemMessage` with a `HumanMessage` built from the paper and question. That works well when your function calls the model directly.

**Use a chat template as a LangChain step.** The same rule, paper, and question produce the same two messages. The template can also be connected to a real model using `prompt | model`. The `|` connects two steps. The prompt fills in the abstract and question, then the model receives the result. The caller supplies named inputs once. Choose this approach when you want LangChain to connect the prompt to the next step. You'll learn how those connections work in Exercise 009. [LangChain Runnable composition](https://reference.langchain.com/python/langchain-core/runnables/base/Runnable)

## Your task

**What you’ll write** in `src/exercise/exercise_5/solution.py`

- `build_prompt()` stores the rule and the message layout.
- `ask()` fills the template and returns the reply from whatever receives the messages.
- `Preview.invoke()` prints the messages and returns a placeholder reply.
- `main()` uses the same template for two questions.

The program runs locally. Type the Python blocks in order into the same file. If you already started, replace the matching code as you go so each definition appears once.

1. **Import the LangChain classes**

   **Why this step** — We need one class to define the chat template and another to create the preview reply.

   👉 **Action** — Create `src/exercise/exercise_5/solution.py` if needed. Put these imports at the top of the file.

   ```python
   from langchain_core.messages import AIMessage
   from langchain_core.prompts import ChatPromptTemplate
   ```

   **How it works** — `ChatPromptTemplate` describes the messages we will send. `AIMessage` holds a reply. Our local preview will create one with fixed text. [ChatPromptTemplate reference](https://reference.langchain.com/python/langchain-core/prompts/chat/ChatPromptTemplate), [AIMessage reference](https://reference.langchain.com/python/langchain-core/messages/ai/AIMessage)

   **Expected result** — The file has both imports.

2. **Build the paper question template**

   **Why this step** — The app can reuse one rule even when the paper or question changes.

   👉 **Action** — In `solution.py`, add this below the imports.

   ```python
   def build_prompt():
       return ChatPromptTemplate(
           [
               (
                   "system",
                   'Answer only from the abstract. If the answer is missing, say "Not stated".',
               ),
               ("human", "Abstract: {abstract}\nQuestion: {question}"),
           ]
       )
   ```

   **How it works** — `ChatPromptTemplate` takes the pairs in order and uses their first values as roles. The system text is fixed. The human text has two required slots, `abstract` and `question`. The `\n` starts the question on a new line. [ChatPromptTemplate constructor](https://reference.langchain.com/python/langchain-core/prompts/chat/ChatPromptTemplate)

   **Expected result** — `build_prompt()` returns a reusable template that produces a system message first and a human message second.

3. **Fill the template and send the messages**

   **Why this step** — The caller supplies the template and the recipient, so the same function works with our preview or a real chat model.

   👉 **Action** — In `solution.py`, add this below `build_prompt()`.

   ```python
   def ask(model, prompt, abstract, question):
       messages = prompt.format_messages(abstract=abstract, question=question)
       return model.invoke(messages)
   ```

   **How it works** — `prompt.format_messages(...)` fills the named slots on the supplied template and returns a fresh message list. Text inserted into a slot keeps its braces, spaces, and line breaks. An empty string is a value. A missing slot raises `KeyError` before the recipient is called. `model.invoke(messages)` receives the list once and returns the original reply with any metadata intact. Python passes a timeout back to the caller. [format_messages reference](https://reference.langchain.com/python/langchain-core/prompts/chat/ChatPromptTemplate/format_messages), [LangChain message inputs and replies](https://docs.langchain.com/oss/python/langchain/messages#basic-usage)

   **Expected result** — Each call uses its own abstract and question. A template that requires another field such as `citation` raises `KeyError` with zero calls to `model.invoke()`. A timeout reaches the caller after one attempt.

4. **Write a local preview**

   **Why this step** — Printing the messages lets you inspect the roles and text that a chat model would receive.

   👉 **Action** — In `solution.py`, add this class below `ask()`.

   ```python
   class Preview:
       def invoke(self, messages):
           for message in messages:
               print(message.type.title())
               print(message.content)
           return AIMessage(content="Preview complete.")
   ```

   **How it works** — This class supplies the `invoke()` method that `ask()` calls. `message.type` identifies the role and `message.content` contains its text. `.title()` displays `system` as `System` and `human` as `Human`. `AIMessage(content=...)` wraps the fixed reply. [LangChain message fields](https://docs.langchain.com/oss/python/langchain/messages), [AIMessage constructor](https://reference.langchain.com/python/langchain-core/messages/ai/AIMessage)

   **Expected result** — Each message prints with its role on one line and its text underneath. The preview returns an `AIMessage` with the text `Preview complete.`.

5. **Ask two questions about one abstract**

   **Why this step** — Keeping the paper fixed makes it easy to see which message changes when you ask a new question.

   👉 **Action** — In `solution.py`, add this below the `Preview` class. Start `def main()` and the final `if` at the left edge.

   ```python
   def main():
       model = Preview()
       prompt = build_prompt()
       abstract = "We used 200 questions."

       ask(model, prompt, abstract, "How many questions were evaluated?")
       print()
       ask(model, prompt, abstract, "Which model was used?")


   if __name__ == "__main__":
       main()
   ```

   **How it works** — Both calls share the preview, template, and abstract. Only the question changes. The final `if` starts the preview when you run the file as a script. Importing the file only makes the definitions available.

   **Expected result** — Running the script prints both previews in order. Importing the file prints nothing.

6. **Run the preview**

   **Why this step** — The output lets you check which text stays fixed and which text changes.

   👉 **Action** — From the repository root, run this command.

   ```sh
   uv run --locked python src/exercise/exercise_5/solution.py
   ```

   **How it works** — The command starts the file using the project's locked dependencies. `main()` calls your local preview twice.

   **Expected result** — Both system messages and abstracts match. The question changes.

   ```text
   System
   Answer only from the abstract. If the answer is missing, say "Not stated".
   Human
   Abstract: We used 200 questions.
   Question: How many questions were evaluated?

   System
   Answer only from the abstract. If the answer is missing, say "Not stated".
   Human
   Abstract: We used 200 questions.
   Question: Which model was used?
   ```

7. **Run the tests**

   **Why this step** — The checks confirm that your functions also work with other templates, missing inputs, and timeouts.

   👉 **Action** — From the repository root, run this command.

   ```sh
   uv run --locked python -m pytest -qx --tb=short --show-capture=no src/exercise/exercise_5
   ```

   **How it works** — pytest loads `solution.py` and checks the message order, reply, and preview. It stops at the first failure. Use the step number in the failure message to find the code to review.

   **Expected result** — The summary reports `15 passed`.
