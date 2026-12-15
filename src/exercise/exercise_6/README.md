# 006 · Select few-shot examples for missing evidence

## 5-minute lesson

Suppose a researcher asks how many people took part in a study. Its abstract only says “Participants completed a survey.” The paper question template from Exercise 005 can give a rule such as “If the abstract leaves out the answer, reply ‘Not stated.’”

You can also show the model a **worked example**. Give it an earlier question and the answer you would want for that question.

| Example abstract | Example question | Example answer |
| --- | --- | --- |
| Participants completed a survey. | How many people participated? | Not stated. |

**Few-shot prompting** means putting a small set of worked examples into the prompt before the new request. LangChain's `FewShotChatMessagePromptTemplate` turns each example into a human message and an AI message. The AI messages contain sample answers you wrote. [LangChain few-shot chat template](https://reference.langchain.com/python/langchain-core/prompts/few_shot/FewShotChatMessagePromptTemplate)

**Quick check** — If the example says “24 people participated” and the new abstract gives no count, what answer should the new question get?

**Answer** — “Not stated.” The count belongs to the example study. The example shows how to answer, and the new abstract supplies the facts.

## What you'll practice

Write a selector that picks examples by question topic, then preview the messages for two questions about the same paper. Everything runs locally. You’ll see the sample answers in the prompt without calling a model.

## Why it matters

Take the same question about a survey whose abstract omits the participant count. A rule-only prompt says to reply “Not stated.” Adding a worked example shows the exact wording you want and gives the model a concrete case where an abstract discusses participants without counting them.

When your assistant handles several topics, use a selector to show examples of the kind of evidence the question needs. For a question about sample size, you can show both a reported count and a missing count. For a question about limitations, you can show examples about limitations. This exercise previews that selection. A real model's answer can still vary.

## Your task

**What you’ll write** in `src/exercise/exercise_6/solution.py`

- `TopicSelector` stores examples and picks those that match a topic.
- `build_prompt()` puts the instruction, example messages, and new question in order.
- `render_prompt()` fills the prompt with the values for one request.
- `main()` prints the prompt for two questions.

Type the Python blocks in order into the same file.

1. **Add the imports and sample examples**

   **Why this step** — We need examples that show how to answer when evidence is present or missing.

   👉 **Action** — Create `src/exercise/exercise_6/solution.py` and type this at the top.

   ```python
   from langchain_core.example_selectors import BaseExampleSelector
   from langchain_core.prompts import ChatPromptTemplate, FewShotChatMessagePromptTemplate


   EXAMPLES = [
       {
           "topic": "sample_size",
           "abstract": "The study enrolled 24 volunteers.",
           "question": "How many volunteers were enrolled?",
           "answer": "24 volunteers.",
       },
       {
           "topic": "sample_size",
           "abstract": "Volunteers completed a survey.",
           "question": "How many volunteers participated?",
           "answer": "Not stated.",
       },
       {
           "topic": "limitations",
           "abstract": "The authors note that recruiting from one hospital limits the study.",
           "question": "What limitation did the authors report?",
           "answer": "Recruitment from one hospital.",
       },
       {
           "topic": "limitations",
           "abstract": "The authors compared two survey methods.",
           "question": "What limitation did the authors report?",
           "answer": "Not stated.",
       },
   ]
   ```

   **How it works** — Each fictional example has a topic for selection and three fields for rendering the messages. `BaseExampleSelector` defines the methods LangChain uses to manage and select examples. The two prompt classes turn text templates and examples into chat messages. [Selector API](https://reference.langchain.com/python/langchain-core/example_selectors/base/BaseExampleSelector), [Chat template API](https://reference.langchain.com/python/langchain-core/prompts/chat/ChatPromptTemplate), [Few-shot chat template API](https://reference.langchain.com/python/langchain-core/prompts/few_shot/FewShotChatMessagePromptTemplate)

   **Expected result** — Each topic has two examples. One gives a supported answer and the other says “Not stated.”

2. **Choose examples by topic**

   **Why this step** — Selecting by topic gives the model examples that match the kind of evidence the question asks for.

   👉 **Action** — In `solution.py`, add this class below `EXAMPLES`.

   ```python
   class TopicSelector(BaseExampleSelector):
       def __init__(self, examples):
           self.examples = list(examples)

       def add_example(self, example):
           self.examples.append(example)

       def select_examples(self, input_variables):
           topic = input_variables.get("topic")
           return [example for example in self.examples if example["topic"] == topic]
   ```

   **How it works** — `add_example()` appends one example to this selector's list. LangChain passes the current values to `select_examples()` as a dictionary. The method returns all exact topic matches in their stored order. The caller supplies the topic, so selection works locally without an embeddings service. [Adding examples](https://reference.langchain.com/python/langchain-core/example_selectors/base/BaseExampleSelector/add_example), [Selecting examples](https://reference.langchain.com/python/langchain-core/example_selectors/base/BaseExampleSelector/select_examples)

   **Expected result** — For `{"topic": "sample_size"}`, the selector returns the two sample-size examples. An unknown or omitted topic produces an empty list.

3. **Put the examples before the new question**

   **Why this step** — The prompt needs to show how to answer before it asks about the current paper.

   👉 **Action** — In `solution.py`, add this below `TopicSelector`.

   ```python
   def build_prompt(selector):
       example_prompt = ChatPromptTemplate(
           [
               ("human", "Abstract: {abstract}\nQuestion: {question}"),
               ("ai", "{answer}"),
           ]
       )
       few_shot = FewShotChatMessagePromptTemplate(
           input_variables=["topic"],
           example_selector=selector,
           example_prompt=example_prompt,
       )
       return ChatPromptTemplate(
           [
               (
                   "system",
                   "Answer only from the abstract for the current question. "
                   "If it leaves out the answer, reply Not stated.",
               ),
               few_shot,
               ("human", "Abstract: {abstract}\nQuestion: {question}"),
           ]
       )
   ```

   **How it works** — `example_selector` supplies matching rows. `example_prompt` formats each row into a human question and a sample AI answer. The outer template places those pairs between the system instruction and the current human question. The topic helps choose rows and stays out of the message text. [Few-shot chat template API](https://reference.langchain.com/python/langchain-core/prompts/few_shot/FewShotChatMessagePromptTemplate)

   **Expected result** — With two matching examples, the rendered roles will be system, human, AI, human, AI, human.

4. **Render the messages for one request**

   **Why this step** — Passing the topic, abstract, and question at render time lets you reuse one template across papers.

   👉 **Action** — In `solution.py`, add this below `build_prompt()`.

   ```python
   def render_prompt(prompt, topic, abstract, question):
       return prompt.format_messages(topic=topic, abstract=abstract, question=question)
   ```

   **How it works** — `format_messages()` passes the inputs through the template and returns a list of chat messages. The selector uses `topic`, and the last human message uses the current `abstract` and `question`. [format_messages API](https://reference.langchain.com/python/langchain-core/prompts/chat/ChatPromptTemplate/format_messages)

   **Expected result** — With an unknown topic, the list still contains the system instruction and the current human message. It has zero example pairs.

5. **Print two previews**

   **Why this step** — Keeping the abstract fixed makes it easy to see how changing the topic changes the examples.

   👉 **Action** — In `solution.py`, add this below `render_prompt()`.

   ```python
   def main():
       prompt = build_prompt(TopicSelector(EXAMPLES))
       abstract = "The study surveyed 80 participants."
       requests = [
           ("sample_size", "How many people participated?"),
           ("limitations", "Which limitation did the authors report?"),
       ]

       for topic, question in requests:
           print(f"Topic: {topic}")
           for message in render_prompt(prompt, topic, abstract, question):
               print(f"{message.type}: {message.content}")
           print()


   if __name__ == "__main__":
       main()
   ```

   **How it works** — The loop renders the same template twice. `message.type` gives the role and `message.content` gives the text. The final `if` starts the preview when you run the file. [LangChain message fields](https://docs.langchain.com/oss/python/langchain/messages)

   **Expected result** — Running the file shows two previews. Importing it makes the definitions available and prints nothing.

6. **Run the preview**

   **Why this step** — You can check which examples a model would see for each request.

   👉 **Action** — From the repository root, run this command.

   ```sh
   uv run --locked python src/exercise/exercise_6/solution.py
   ```

   **How it works** — Each block shows a topic, the message list, and the current question at the end.

   **Expected result** — The sample-size preview contains `ai: 24 volunteers.`. The limitations preview contains `ai: Recruitment from one hospital.`. Both previews contain `ai: Not stated.` as a worked example. Both end with a question about the current abstract, `The study surveyed 80 participants.`

7. **Run the tests**

   **Why this step** — The checks confirm that selection and rendering work with new inputs as well as the preview.

   👉 **Action** — From the repository root, run this command.

   ```sh
   uv run --locked python -m pytest -qx --tb=short --show-capture=no src/exercise/exercise_6
   ```

   **How it works** — pytest stops at the first failure. Use the step number in the message to find the code to review.

   **Expected result** — The summary reports `6 passed`.
