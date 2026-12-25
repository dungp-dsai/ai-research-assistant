# 014 · Run lookups one at a time or in batches

## 5-minute lesson

Suppose a reviewer asks for excerpts from three fictional papers, in the order B, A, C. Each lookup spends most of its time waiting. With a batch limit of two, LangChain can start two lookups and start the third when a slot opens. The result list still follows B, A, C, even if A finishes first. [LangChain batch reference](https://reference.langchain.com/python/langchain-core/runnables/base/Runnable/batch)

**Quick check** — If you change the limit from two to one, what happens?  
**Answer** — Only one lookup runs at a time. The three results still come back in the same order.

## What you'll practice

Run four variations of the same lookup in your terminal. The local functions `lookup_excerpt` and `alookup_excerpt` simulate a slow service by waiting briefly and reading a dictionary.

## Why it matters

For B, A, C, a Python loop calling `lookup.invoke(paper_id)` waits for B before starting A. That works well for a few quick lookups or when one lookup needs the previous result.

Give the same three IDs to `lookup.batch(ids, config={"max_concurrency": 2})` when the lookups are independent and spend time waiting. You still get a list in B, A, C order, and two requests can make progress during the same period. For example, a research dashboard could load excerpts for all selected papers while keeping the number of open requests low. In an async web handler, use `await lookup.abatch(...)` so the event loop can run other tasks while lookups wait. A concurrency limit caps in-flight work. A requests-per-minute quota needs separate rate limiting. [LangChain batch guide](https://docs.langchain.com/oss/python/langchain/models#batch)

## Your task

**What you’ll write** in `src/exercise/exercise_14/solution.py`

- `lookup_excerpt()` and `alookup_excerpt()` read the same local excerpts with two kinds of waits.
- `build_lookup()` gives both functions to one LangChain step.
- `fetch_batch()` and `afetch_batch()` apply a caller-supplied concurrency limit.
- `preview_async()` and `main()` print single and batch results.

Start with an empty file and type the Python blocks in order. Everything runs locally.

1. **Set up the fictional excerpts**

   **Why this step** — Both versions of the lookup need the same records.

   👉 **Action** — Create `src/exercise/exercise_14/solution.py` and type this at the top.

   ~~~python
   import asyncio
   import time

   from langchain_core.runnables import RunnableLambda


   EXCERPTS = {
       "paper-a": "Recall improved.",
       "paper-b": "Precision fell.",
       "paper-c": "Accuracy held steady.",
   }
   ~~~

   **How it works** — This dictionary maps paper IDs to excerpt strings. `RunnableLambda` wraps a Python function in a LangChain step. The two standard library modules supply different ways to wait, which you'll use next. [Python dictionaries](https://docs.python.org/3.12/library/stdtypes.html#mapping-types-dict) · [RunnableLambda](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableLambda)

   **Expected result** — The module has three excerpt records.

2. **Write the two lookup functions**

   **Why this step** — A synchronous caller and an async caller both need to read excerpts.

   👉 **Action** — Leave two blank lines below `EXCERPTS` in `solution.py` and append these functions.

   ~~~python
   def lookup_excerpt(paper_id):
       time.sleep(0.02)
       return EXCERPTS.get(paper_id, "No excerpt found.")


   async def alookup_excerpt(paper_id):
       await asyncio.sleep(0.02)
       return EXCERPTS.get(paper_id, "No excerpt found.")
   ~~~

   **How it works** — `time.sleep(0.02)` pauses the calling thread for about 20 milliseconds. `async def` defines a function whose call produces a coroutine, a piece of work Python can run through an event loop. When that coroutine reaches `await asyncio.sleep(0.02)`, it pauses and lets the loop run other work until the wait ends. Both sleep calls are here to model waiting. After the wait, `EXCERPTS.get(paper_id, default)` returns either the stored excerpt or the default string. [time.sleep](https://docs.python.org/3.12/library/time.html#time.sleep) · [Python coroutines and asyncio.sleep](https://docs.python.org/3.12/library/asyncio-task.html#asyncio.sleep) · [dict.get](https://docs.python.org/3.12/library/stdtypes.html#dict.get)

   **Expected result** — Both versions yield `"Precision fell."` for `"paper-b"` and `"No excerpt found."` for an unknown ID.

3. **Make a step with both versions**

   **Why this step** — One step can then serve callers using either execution style.

   👉 **Action** — Leave two blank lines below `alookup_excerpt()` in `solution.py` and append this function.

   ~~~python
   def build_lookup():
       return RunnableLambda(lookup_excerpt, afunc=alookup_excerpt)
   ~~~

   **How it works** — Pass the function names so LangChain can call them when an ID arrives. `lookup.invoke(paper_id)` calls the first function and waits for its result. `await lookup.ainvoke(paper_id)` uses the function supplied as `afunc` and gives the caller the resulting string. `RunnableLambda` can also adapt a sync-only function for async callers. We supply an explicit async function here so you can see where it yields control during the wait. [RunnableLambda](https://reference.langchain.com/python/langchain-core/runnables/base/RunnableLambda) · [invoke](https://reference.langchain.com/python/langchain-core/runnables/base/Runnable/invoke) · [ainvoke](https://reference.langchain.com/python/langchain-core/runnables/base/Runnable/ainvoke)

   **Expected result** — `build_lookup()` returns a Runnable with both calling styles available.

4. **Run a batch with a limit**

   **Why this step** — Each batch should overlap independent lookups up to the caller's chosen limit.

   👉 **Action** — Leave two blank lines below `build_lookup()` in `solution.py` and append these functions.

   ~~~python
   def fetch_batch(lookup, paper_ids, limit):
       return lookup.batch(paper_ids, config={"max_concurrency": limit})


   async def afetch_batch(lookup, paper_ids, limit):
       return await lookup.abatch(paper_ids, config={"max_concurrency": limit})
   ~~~

   **How it works** — Pass a list of IDs and one config dictionary. Use a positive integer for `limit`. For this Runnable, `batch` calls `invoke` on worker threads and returns when the batch finishes. `abatch` schedules `ainvoke` calls as async work, so other tasks can run while you await the result. LangChain uses `max_concurrency` to cap the number of active lookups in each batch. Both methods return a list in input order. An empty list returns an empty list. An unknown ID takes up one result slot with the fallback from Step 2. [batch](https://reference.langchain.com/python/langchain-core/runnables/base/Runnable/batch) · [abatch](https://reference.langchain.com/python/langchain-core/runnables/base/Runnable/abatch) · [RunnableConfig](https://reference.langchain.com/python/langchain-core/runnables/config/RunnableConfig)

   **Expected result** — With three IDs and a limit of two, both helpers return all three results in order.

5. **Print a single result and a batch in both styles**

   **Why this step** — Using the same inputs makes it easy to compare the two styles from the terminal.

   👉 **Action** — Leave two blank lines below `afetch_batch()` in `solution.py` and append this code. Start each definition and the final `if` at the left edge.

   ~~~python
   async def preview_async(lookup, paper_ids):
       print("Async one", await lookup.ainvoke(paper_ids[0]))
       print("Async batch", await afetch_batch(lookup, paper_ids, 2))


   def main():
       lookup = build_lookup()
       paper_ids = ["paper-b", "paper-a", "paper-c"]
       print("Sync one", lookup.invoke(paper_ids[0]))
       print("Sync batch", fetch_batch(lookup, paper_ids, 2))
       asyncio.run(preview_async(lookup, paper_ids))


   if __name__ == "__main__":
       main()
   ~~~

   **How it works** — `paper_ids[0]` selects the first ID for the single lookup. `print` puts the label and result on one line. `asyncio.run` starts an event loop for the coroutine created by `preview_async(...)` and closes the loop afterward. The final guard calls `main()` when you launch the script. [Python sequence operations](https://docs.python.org/3.12/library/stdtypes.html#common-sequence-operations) · [print](https://docs.python.org/3.12/library/functions.html#print) · [asyncio.run](https://docs.python.org/3.12/library/asyncio-runner.html#asyncio.run) · [Python entry points](https://docs.python.org/3.12/library/__main__.html#idiomatic-usage)

   **Expected result** — The program prints four lines. Both batches use the limit of two.

6. **Run the program**

   **Why this step** — The output lets you check that both styles preserve the requested order.

   👉 **Action** — Run this from the project root.

   ~~~sh
   uv run --locked python src/exercise/exercise_14/solution.py
   ~~~

   **How it works** — uv runs Python with the project dependencies and checks that the lockfile is up to date. [uv run](https://docs.astral.sh/uv/reference/cli/#uv-run--locked)

   **Expected result** — Both single calls show B, and both batch lists follow B, A, C.

   ~~~text
   Sync one Precision fell.
   Sync batch ['Precision fell.', 'Recall improved.', 'Accuracy held steady.']
   Async one Precision fell.
   Async batch ['Precision fell.', 'Recall improved.', 'Accuracy held steady.']
   ~~~

7. **Verify the batch limits**

   **Why this step** — Printing the expected list alone cannot tell you whether lookups overlapped or stayed under the limit.

   👉 **Action** — Run this from the project root.

   ~~~sh
   uv run --locked python -m pytest -qx --tb=short --show-capture=no src/exercise/exercise_14
   ~~~

   **How it works** — The tests run both kinds of lookups and observe how many calls are active together at limits of one and two. They also check empty batches, a changed input order, an unknown ID and the script's output. If a check fails, start with the step number in its message. [Running pytest](https://docs.pytest.org/en/stable/how-to/usage.html)

   **Expected result** — Look for this count. The elapsed time can vary.

   ~~~text
   10 passed
   ~~~

