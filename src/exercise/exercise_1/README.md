# 001 · Ask Gemini about a research paper

## What you'll practice

You'll send two questions to Gemini through LangChain. You'll see how a reply contains both the answer you can read and extra details, such as how many tokens the request used.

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

10. Gemini needs a key to accept your requests.

    👉 **Set `GOOGLE_API_KEY`** in your terminal environment using your [Gemini Developer API key](https://aistudio.google.com/apikey). Keep the key out of your code and output. If it's missing, have the demo name the missing setting and stop.

11. You need a real chat model to see what Gemini sends back.

    👉 **Create one [`ChatGoogleGenerativeAI`](https://docs.langchain.com/oss/python/integrations/chat/google_generative_ai) client** in `main()` using an available Gemini model.

12. Changing just the question makes it easier to see what the abstract supports.

    👉 **Call `ask` twice** in `main()` with that client and `sample.txt`. Use these questions in order. Print each answer and its total token count when available.

    - `How many GPUs did the team use for English-to-French training?`
    - `Which GPU model did the team use for English-to-French training?`

13. A confident answer can still go beyond the evidence.

    👉 **Run the demo** from the project root. This sends the abstract and questions to Google in two requests that may incur charges.

    ```sh
    uv run --locked python src/exercise/exercise_1/solution.py --live
    ```

    Compare both replies with the [abstract](https://arxiv.org/abs/1706.03762). Did Gemini report eight GPUs? If it named a GPU model, can you find that name in the abstract?

When you're ready, run this from the project root to check your work.

```sh
uv run --locked python -m pytest -qx src/exercise/exercise_1
```
