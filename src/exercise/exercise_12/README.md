# 012 · Clean excerpts and keep their sources

## 5-minute lesson

A research assistant receives an excerpt from a fictional paper. The record contains `{"source": "paper-a", "page": 7, "excerpt": "Recall\n improved."}`. Search needs the text on one line. The reviewer also needs the original excerpt and page to check a quote.

A `RunnableLambda` wraps a function that turns the excerpt into `"Recall improved."`. `RunnablePassthrough.assign()` runs that step on the record and adds its result under `clean_excerpt`. The output still includes the original excerpt, source, and page. [RunnableLambda](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableLambda), [RunnablePassthrough.assign](https://reference.langchain.com/python/langchain-core/runnables/passthrough/RunnablePassthrough/assign)

**Quick check** — If the input page changes from 7 to 9, what changes in the output?

**Answer** — The output page becomes 9. The cleaned text stays the same because the cleanup step reads only the excerpt.

## What you'll practice

Build a local chain and run it in the terminal with two fictional excerpts. Each result contains clean text for search and the original details a reviewer needs to find it.

## Why it matters

For the page 7 record above, a Python function can copy the dictionary and add `"clean_excerpt": "Recall improved."`. That works well when the cleanup lives in one function.

Use `.assign()` when the value you want to add already comes from a Runnable or a chain of steps. In Exercise 011, you gave an abstract to named branches and collected their results. Here you get a named result **and the original record**. For example, a later chain could extract a finding using `clean_excerpt`, then use `source` and `page` to show where the finding came from. [RunnableAssign reference](https://reference.langchain.com/python/langchain-core/runnables/passthrough/RunnableAssign)

## Your task

**What you’ll write** in `src/exercise/exercise_12/solution.py`

- `prepare_excerpt()` turns whitespace runs into single spaces.
- `build_record_chain()` adds the cleaned text to the source record.
- `main()` prints the enriched records for two papers.

Start with an empty file and append the Python blocks in order. The program runs locally.

1. **Import the chain components**

   **Why this step** — We need to turn the cleanup function into a chain step and keep the input fields alongside its result.

   👉 **Action** — Create `src/exercise/exercise_12/solution.py` and type this at the top.

   ~~~python
   from langchain_core.runnables import RunnableLambda, RunnablePassthrough
   ~~~

   **How it works** — `RunnableLambda` wraps a Python function so LangChain can run it as a step. A plain `RunnablePassthrough()` returns its input as supplied. Its `.assign()` method is the form that adds named results to a dictionary. [RunnableLambda](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableLambda), [RunnablePassthrough](https://reference.langchain.com/python/langchain-core/runnables/passthrough/RunnablePassthrough)

   **Expected result** — Both names are available in the file.

2. **Prepare the searchable text**

   **Why this step** — Removing extra spaces and line breaks gives us one line to pass to a later search step.

   👉 **Action** — In `solution.py`, leave two blank lines below the import, then add this function.

   ~~~python
   def prepare_excerpt(record):
       excerpt = record["excerpt"]
       return " ".join(excerpt.split())
   ~~~

   **How it works** — The input is a dictionary whose `excerpt` field is a string. `excerpt.split()` with no arguments splits on runs of whitespace, including spaces, tabs, and line breaks. It returns a list of the text pieces. `" ".join(...)` joins them with one space between each piece. A whitespace-only excerpt splits into an empty list and joins into `""`. A missing `excerpt` key raises `KeyError` at the dictionary lookup. This function reads the original excerpt and returns a separate string. [Python dictionary operations](https://docs.python.org/3.12/library/stdtypes.html#mapping-types-dict), [Python split](https://docs.python.org/3.12/library/stdtypes.html#str.split), [Python join](https://docs.python.org/3.12/library/stdtypes.html#str.join)

   **Expected result** — `"  Recall\n improved.  "` becomes `"Recall improved."`.

3. **Add the clean text beside the source**

   **Why this step** — The next step needs clean text and the source fields that let a reviewer trace it back.

   👉 **Action** — In `solution.py`, leave two blank lines below `prepare_excerpt()`, then add this function.

   ~~~python
   def build_record_chain():
       cleanup = RunnableLambda(prepare_excerpt)
       return RunnablePassthrough.assign(clean_excerpt=cleanup)
   ~~~

   **How it works** — `RunnableLambda(prepare_excerpt)` makes the cleanup a Runnable you could also invoke on its own. `.assign()` accepts a function directly too. Here you can see the cleanup as a separate step before you attach it to the record. [RunnableLambda](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableLambda), [RunnablePassthrough.assign](https://reference.langchain.com/python/langchain-core/runnables/passthrough/RunnablePassthrough/assign)

   `RunnablePassthrough.assign(clean_excerpt=cleanup)` returns a `RunnableAssign`, which takes a dictionary. When you invoke it, `cleanup` receives the whole input dictionary. LangChain puts the returned string under `clean_excerpt` and combines it with the original fields in a new dictionary. Extra fields such as a section title carry through too. If the input already has `clean_excerpt`, the output uses the new value. The caller's dictionary keeps its original values. [RunnableAssign](https://reference.langchain.com/python/langchain-core/runnables/passthrough/RunnableAssign)

   **Expected result** — `build_record_chain()` returns a Runnable. One call to `invoke(record)` returns the original fields plus the computed `clean_excerpt`.

4. **Review two source records**

   **Why this step** — Two sources can have the same cleaned text and still need different citations.

   👉 **Action** — In `solution.py`, leave two blank lines below `build_record_chain()`, then add this code. Start `def main()` and the final `if` at the left edge.

   ~~~python
   def main():
       chain = build_record_chain()
       first = {"source": "paper-a", "page": 7, "excerpt": "Recall\n improved."}
       second = {"source": "paper-b", "page": 2, "excerpt": "Recall improved."}

       print(chain.invoke(first))
       print(chain.invoke(second))


   if __name__ == "__main__":
       main()
   ~~~

   **How it works** — `chain.invoke(first)` sends a single dictionary through the assignment step and returns one enriched record. The second call uses the same chain with a different input. `print()` shows the dictionary, including escaped line breaks inside the original excerpt. Python runs the final `if` body when you start this file as a script. [LangChain Runnable methods](https://reference.langchain.com/python/langchain-core/runnables/base/Runnable), [Python __main__](https://docs.python.org/3.12/library/__main__.html)

   **Expected result** — Both records have `"Recall improved."` as `clean_excerpt`, while their source IDs and page numbers differ.

5. **Run the example**

   **Why this step** — Seeing both records lets you check that cleaning the text preserved its source.

   👉 **Action** — From the repository root, run this command.

   ~~~sh
   uv run --locked python src/exercise/exercise_12/solution.py
   ~~~

   **How it works** — `uv run` uses the project's Python environment. `--locked` requires an up-to-date lockfile. [uv locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/#automatic-lock-and-sync)

   **Expected result** — The first record still displays `\n` in `excerpt`, and both records carry their clean text and original source details.

   ~~~text
   {'source': 'paper-a', 'page': 7, 'excerpt': 'Recall\n improved.', 'clean_excerpt': 'Recall improved.'}
   {'source': 'paper-b', 'page': 2, 'excerpt': 'Recall improved.', 'clean_excerpt': 'Recall improved.'}
   ~~~

6. **Run the tests**

   **Why this step** — The checks exercise blank text, source records with extra fields, and repeated calls with different excerpts.

   👉 **Action** — From the repository root, run this command.

   ~~~sh
   uv run --locked python -m pytest -qx --tb=short --show-capture=no src/exercise/exercise_12
   ~~~

   **How it works** — pytest stops at the first failed check. Find the step number in the message and compare your code with that block. [pytest command-line flags](https://docs.pytest.org/en/stable/reference/reference.html#command-line-flags)

   **Expected result** — The summary reports `8 passed`.
