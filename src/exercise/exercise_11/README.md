# 011 · Extract objectives and limitations in parallel

## 5-minute lesson

A fictional abstract contains two lines, `Objective: Compare two reading schedules.` and `Limitations: One classroom.` A reviewer wants both pieces of text. Each can be found directly in the same abstract.

`RunnableParallel` gives the whole abstract to two independent steps. The objective step returns `"Compare two reading schedules."` and the limitations step returns `"One classroom."`. LangChain collects the results in a dictionary under `objective` and `limitations`. Each named step is a **branch**. [LangChain RunnableParallel reference](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableParallel)

**Quick check** — What happens if you remove the `Limitations:` line?

**Answer** — The objective stays the same, and `limitations` becomes `None`. The limitations branch still receives the abstract and finds no matching line.

## What you'll practice

Run a local review in the terminal for two fictional abstracts. A Python helper named `extract_field()` copies text from labeled lines, and you'll see both named results even when a line is missing.

## Why it matters

With the abstract above, two ordinary Python calls work well. Read the objective, read the limitations, and put the two results in a dictionary. These two text lookups finish quickly.

With `RunnableParallel`, give the same abstract to one Runnable. Each branch receives the whole abstract and can start before the other finishes. LangChain returns the same dictionary. Exercise 010 used a sequence because each step needed the previous step's result. Here, each branch needs the original input. Choose parallel branches when independent steps spend time waiting. For example, two model calls could read the same abstract for different purposes, and both requests could be in flight at once. [LangChain RunnableParallel reference](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableParallel)

## Your task

**What you’ll write** in `src/exercise/exercise_11/solution.py`

- `extract_field()` reads one labeled line from an abstract.
- `build_review()` joins two branches that read the objective and limitations.
- `main()` prints the review of a complete abstract and one with no limitations line.

Start with an empty file and append the Python blocks in order. The program runs locally on the text you type.

1. **Import the parallel chain components**

   **Why this step** — We need to turn functions into LangChain steps and run those steps together.

   👉 **Action** — Create `src/exercise/exercise_11/solution.py` and type this at the top.

   ~~~python
   from langchain_core.runnables import RunnableLambda, RunnableParallel
   ~~~

   **How it works** — `RunnableLambda` wraps a Python function as a Runnable. `RunnableParallel` combines named Runnables so they receive the same input and their outputs come back under their names. [RunnableLambda](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableLambda), [RunnableParallel](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableParallel)

   **Expected result** — Both names are available for the next steps.

2. **Read one labeled line**

   **Why this step** — Both branches need a way to read their own field and signal when the text is missing.

   👉 **Action** — In `solution.py`, leave two blank lines below the import, then add this function.

   ~~~python
   def extract_field(abstract, label):
       for line in abstract.splitlines():
           heading, separator, text = line.partition(":")
           if separator and heading.strip() == label:
               return text.strip() or None
       return None
   ~~~

   **How it works** — `abstract.splitlines()` gives the loop one line at a time. `line.partition(":")` breaks the line at its first colon and returns the heading, the separator, and the remaining text. Later colons stay in the text. A line without a colon has an empty separator and is skipped. `.strip()` removes outside whitespace so a padded heading can still match the exact label. The first matching line supplies its trimmed text. If that text is empty, `or None` returns `None`. The final `return None` handles an absent label. [Python string methods](https://docs.python.org/3.12/library/stdtypes.html#string-methods), [Python Boolean operations](https://docs.python.org/3.12/library/stdtypes.html#boolean-operations-and-or-not)

   **Expected result** — With `"Limitations: Scope: one classroom."` and the label `"Limitations"`, the helper returns `"Scope: one classroom."`. A blank or absent limitations line yields `None`.

3. **Send the abstract to both branches**

   **Why this step** — The objective and limitations can be read independently from the same abstract.

   👉 **Action** — In `solution.py`, leave two blank lines below `extract_field()`, then add this function.

   ~~~python
   def build_review():
       objective = RunnableLambda(
           lambda abstract: extract_field(abstract, "Objective")
       )
       limitations = RunnableLambda(
           lambda abstract: extract_field(abstract, "Limitations")
       )
       return RunnableParallel(objective=objective, limitations=limitations)
   ~~~

   **How it works** — Each `lambda` defines a small function that takes `abstract` and returns the value of `extract_field()` for its label. `RunnableLambda` receives the function and returns a Runnable LangChain can call later. In `RunnableParallel(...)`, the keyword on the left of each `=` becomes a key in the output dictionary. The Runnable on the right supplies its result. LangChain also accepts a dictionary of branches. Here the keyword form puts each output name next to its branch. [Python lambda expressions](https://docs.python.org/3.12/reference/expressions.html#lambdas), [RunnableLambda](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableLambda), [RunnableParallel](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableParallel)

   Calling `review.invoke(abstract)` gives both branches the same string and lets them run at the same time. It waits for both results and returns the dictionary. A branch that returns `None` still has a key in that dictionary. [RunnableParallel.invoke](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableParallel/invoke)

   **Expected result** — `build_review()` returns one `RunnableParallel`. A review has both `objective` and `limitations` keys, regardless of the order of the labeled lines or which field is missing.

4. **Run both sample reviews**

   **Why this step** — Two abstracts show what comes back with and without a limitations line.

   👉 **Action** — In `solution.py`, leave two blank lines below `build_review()`, then add this code. Start `def main()` and the last `if` at the left edge.

   ~~~python
   def main():
       review = build_review()
       complete = "Objective: Compare two reading schedules.\nLimitations: One classroom."
       incomplete = "Objective: Measure reading time."

       print(review.invoke(complete))
       print(review.invoke(incomplete))


   if __name__ == "__main__":
       main()
   ~~~

   **How it works** — Each call to `review.invoke()` takes one abstract and returns both branch results. `print()` displays that dictionary on one line. The final `if` runs `main()` when you launch the file. [RunnableParallel.invoke](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableParallel/invoke), [Python __main__](https://docs.python.org/3.12/library/__main__.html)

   **Expected result** — The first dictionary contains two strings. The second contains a different objective and `None` for limitations.

5. **Run the example**

   **Why this step** — You can check that each output key gets the right text and that missing text is visible.

   👉 **Action** — From the repository root, run this command.

   ~~~sh
   uv run --locked python src/exercise/exercise_11/solution.py
   ~~~

   **How it works** — `uv run` uses the project's Python environment. `--locked` requires an up-to-date lockfile. [uv project locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/#automatic-lock-and-sync)

   **Expected result** — The limitations key appears in both lines.

   ~~~text
   {'objective': 'Compare two reading schedules.', 'limitations': 'One classroom.'}
   {'objective': 'Measure reading time.', 'limitations': None}
   ~~~

6. **Run the tests**

   **Why this step** — The checks use new abstracts and confirm that both branches can start before either finishes.

   👉 **Action** — From the repository root, run this command.

   ~~~sh
   uv run --locked python -m pytest -qx --tb=short --show-capture=no src/exercise/exercise_11
   ~~~

   **How it works** — pytest checks the saved file locally and stops at the first failure. Use the step number in the message to find the code to review. [pytest command-line flags](https://docs.pytest.org/en/stable/reference/reference.html#command-line-flags)

   **Expected result** — The summary reports `9 passed`.
