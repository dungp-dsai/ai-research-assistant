# 001 · Ask Gemini about a paper through Vertex AI

## What you'll practice

You'll use LangChain to ask Gemini two questions through Vertex AI. You'll see how a reply contains both the answer you can read and extra details, such as how many tokens the request used.

## Why it matters

A researcher asks how many GPUs a team used for training and which GPU model they used. The [abstract of *Attention Is All You Need*](https://arxiv.org/abs/1706.03762) answers only the first question. Comparing both replies with the abstract helps you catch claims the source doesn't support.

## Your task

1. The assistant needs one place for the code that answers questions about a paper.

   👉 **Create the file** `src/exercise/exercise_1/solution.py`. If you've started it, keep working in that file.

2. Researchers often ask the same question about different papers.

   👉 **Create a function called** `ask(model, abstract_path, question)`. It takes a chat model, a `pathlib.Path` to the abstract and a question string.

3. A researcher might replace the paper but keep the same filename.

   👉 **Read the current UTF-8 file** on every call. If it's missing, let `FileNotFoundError` reach the caller without contacting the model.

4. A blank file or question would waste a model call.

   👉 **Raise `ValueError`** before contacting the model if either input is empty or contains only whitespace.

5. An earlier answer could influence the next one.

   👉 **Call `model.invoke` once** with one plain string. Include the current abstract and question once each, exactly as written. Leave out previous questions and answers.

6. Retrying a slow request could cost money.

   👉 **Let the original `TimeoutError` reach the caller** without retrying.

7. The researcher needs readable text, while the assistant needs the full reply to track usage.

   👉 **Return the tuple `(reply, text)`**. Keep the original LangChain `AIMessage` unchanged as `reply`. Include all visible text in order in `text`, even across several pieces. Leave out images and metadata.

8. Importing your function should never spend money.

   👉 **Create a function called `main()`** for the demo. Only run the demo when you start the script with `--live`.

9. Both questions need the same evidence.

   👉 **Save the abstract** from [the paper on arXiv](https://arxiv.org/abs/1706.03762) as `src/exercise/exercise_1/sample.txt`. Copy just the abstract, with no title or author list.

10. Google Cloud needs to know who is sending the request.

    👉 **Use Application Default Credentials (ADC)** with an account that has Vertex AI access. If you're setting up ADC locally for the first time, run `gcloud auth application-default login`. Let the Google SDK handle authentication and keep credentials private. [Local ADC setup](https://cloud.google.com/docs/authentication/set-up-adc-local-dev-environment)

11. Vertex AI needs to know which Google Cloud project should receive the usage charges.

    👉 **Create one `ChatGoogleGenerativeAI` client** in `main()`. Set `project` to your Google Cloud project ID, use `vertexai=True` and choose a Gemini model available in that project. [LangChain Gemini integration](https://docs.langchain.com/oss/python/integrations/chat/google_generative_ai)

12. Gemini can return a complete answer even when `reply.usage_metadata` is `None`.

    👉 **Call `ask` twice** in `main()` with the same client and `sample.txt`. Use these questions in order.

    - `How many GPUs did the team use for English-to-French training?`
    - `Which GPU model did the team use for English-to-French training?`

    **Always print each answer.** If the reply includes `total_tokens` in its usage metadata, print that count too. If the count is missing, you can skip it or print a message like `Token usage unavailable`.

    For example, if only the second reply has usage metadata, the researcher should still see both answers and the second reply's token count. Missing metadata on the first reply must never stop the second question.

13. A confident answer can still go beyond the evidence.

    👉 **Run the demo** from the project root. This sends the abstract and questions to Vertex AI in two requests that may incur charges on your Google Cloud project.

    ```sh
    uv run --locked python src/exercise/exercise_1/solution.py --live
    ```

    Compare both replies with the [abstract](https://arxiv.org/abs/1706.03762). Did Gemini report eight GPUs? If it named a GPU model, can you find that name in the abstract?

When you're ready, run this from the project root to check your work. The first failure points to a step above and gives you a hint. After each change, run the same command again.

```sh
uv run --locked python -m pytest -qx --tb=short --show-capture=no src/exercise/exercise_1
```
