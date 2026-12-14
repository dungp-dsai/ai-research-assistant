# 003 · Keep a follow-up in the right conversation

## 5-minute lesson

A researcher asks, “How much did it improve?” Which numbers should Gemini compare?

In Exercise 002, each request stood alone. For a follow-up, the assistant must supply the earlier conversation. A **turn** is one question and its reply. **Message history** is the ordered record of earlier turns. A **session** is the conversation those turns belong to.

Imagine a fictional study where accuracy rose from 62% to 78%. The two requests share a rule and a paper, but the second also needs the first exchange.

```text
Session A
  First request
    System  Use only the abstract.
    Human   [abstract] What were the two accuracy scores?
       └──► AI replies “62% and 78%.”

  Follow-up request
    System  Same rule
    Human   Same abstract and first question
    AI      “62% and 78%.”
    Human   “How many percentage points did it improve?”
       └──► AI replies “16 percentage points.”
```

The first reply becomes part of the next request. Keeping its [LangChain message role](https://docs.langchain.com/oss/python/langchain/messages) tells Gemini which words came from the model. **Session isolation** means each new conversation starts with its own evidence and questions, even when both use the same Gemini client.

**Quick check** — Another researcher starts session B with the same paper. Should their first request include “62% and 78%” from session A's reply?

**Answer** — No. Those numbers may appear in the abstract, but the earlier reply belongs to session A.

## What you'll practice

You'll ask Gemini the same follow-up in two conversations about one paper. You'll see how the first question changes what “that score” refers to.

## Why it matters

The paper uses BLEU to measure translation quality. English-to-German scored **28.4** and English-to-French scored **41.8**. [Paper abstract](https://arxiv.org/abs/1706.03762)

**Conversation 1 · Without history**

> **Researcher** “What was the German score?”\
> **Gemini** “28.4.”\
> **Researcher** “Was that score above 30?”\
> **Possible Gemini reply** “Do you mean the German score or the French score?”

On the second request, the assistant sends the abstract and the follow-up. Gemini sees both scores and has no earlier exchange to tell it which one the researcher means.

**Conversation 2 · With history**

> **Researcher** “What was the German score?”\
> **Gemini** “28.4.”\
> **Researcher** “Was that score above 30?”\
> **Possible Gemini reply** “No. The German score was 28.4, which is 1.6 below 30.”

This time, the second request includes the abstract, the earlier German question and answer, and the follow-up. If the researcher opens a separate conversation about French, the assistant sends that conversation’s own history, where “that score” would refer to 41.8.

## Your task

1. This version of the assistant needs a place to handle two related questions.

   👉 **Create the file** `src/exercise/exercise_3/solution.py`.

2. Each researcher needs a fresh conversation, even when another person just asked about the same paper.

   👉 **Create a function called** `ask_follow_up(model, abstract, question, follow_up)`. Each call starts a new session. Your demo supplies a chat model and three strings containing the paper's abstract, the opening question and the follow-up.

3. The assistant should apply the same evidence rule to both questions.

   👉 **Create a `SystemMessage`** in `ask_follow_up` with this exact text.

   ```text
   Answer only from the abstract. If the answer is missing, say "Not stated".
   ```

4. The first answer should depend only on the current paper and opening question.

   👉 **Send the first request** in `ask_follow_up`. Call the supplied `model.invoke` once with a list of exactly two messages, the system message followed by a `HumanMessage` in this format. Replace the placeholders and add one newline before `Question:`. Preserve all input text, including spaces, tabs, line breaks, braces and quoted instructions.

   ```text
   Abstract: <abstract>
   Question: <question>
   ```

5. Gemini needs the original exchange to understand a phrase like “that score.”

   👉 **Send the follow-up** in `ask_follow_up`. Call the same `model.invoke` once more with a list of exactly four messages in this order.

   1. The system message from the first request.
   2. The full human message from the first request.
   3. The complete first `AIMessage`, including all content blocks, its ID and any metadata.
   4. A new `HumanMessage` containing only the unchanged `follow_up` string, with no label.

   Even if the first answer says “Not stated” or has no usage details, send the follow-up. Keep earlier sessions out of both requests.

6. A researcher may need to inspect the original replies to understand a surprising result.

   👉 **Return the tuple `(first_reply, second_reply)`** from `ask_follow_up`. Keep both original `AIMessage` objects unchanged and in order.

7. Retrying can cost money, and a missing first reply leaves the follow-up without context.

   👉 **Let the original `TimeoutError` reach the caller** immediately. If the first request times out, skip the follow-up. If the second times out, stop there. Never retry either request. The next call to `ask_follow_up` must start fresh, even on the same client.

8. Importing the function should never start a paid conversation.

   👉 **Create a function called `main()`** for the demo. Run it only when the script starts with `--live`. Importing the file or running it without the flag must send zero requests.

9. Both conversations need the same evidence so you can change just the opening question.

   👉 **Save the abstract** of [*Attention Is All You Need*](https://arxiv.org/abs/1706.03762) as `src/exercise/exercise_3/sample.txt` in UTF-8. You can copy your file from Exercise 002.

10. Google needs to know who's making the requests.

    👉 **Use Application Default Credentials (ADC)** with Vertex AI access. Reuse your login or run `gcloud auth application-default login` for [first-time setup](https://cloud.google.com/docs/authentication/set-up-adc-local-dev-environment). Let Google manage credentials, keep them private and leave API keys unset.

11. Reusing a client lets you check whether your code keeps conversations separate.

    👉 **Create one [`ChatGoogleGenerativeAI` client](https://docs.langchain.com/oss/python/integrations/chat/google_generative_ai)** in `main()`. Set `project` to your Google Cloud project ID and `vertexai=True`. Choose a Gemini model available in that project.

12. The same words should refer to a different score in each session.

    👉 **Call `ask_follow_up` twice** in `main()` with that client and the full, unchanged text of the current `sample.txt`. Use these exact questions in order.

    - Session A opens with `What BLEU score did the Transformer achieve for English-to-German translation?`
    - Session B opens with `What BLEU score did the Transformer achieve for English-to-French translation?`
    - Both use the follow-up `Was that score above or below 30 BLEU, and by how much?`

13. The researcher needs to see which answer each follow-up used.

    👉 **Print all four replies' text** in session order, first the opening answer and then its follow-up for each session. Labels are optional. Show all answers even when usage details are missing.

14. You can check the arithmetic yourself to see whether Gemini used the right score.

    👉 **Run the demo** from the project root. `--live` sends the rule, abstract, questions and each session's first reply to Vertex AI in four requests that may incur charges.

    ```sh
    uv run --locked python src/exercise/exercise_3/solution.py --live
    ```

    Compare the replies with the [abstract](https://arxiv.org/abs/1706.03762). The German score of 28.4 is 1.6 below 30. The French score of 41.8 is 11.8 above 30. Which number did each follow-up use?

When you're ready, run this from the project root to check your work.

```sh
uv run --locked python -m pytest -qx --tb=short --show-capture=no src/exercise/exercise_3
```
