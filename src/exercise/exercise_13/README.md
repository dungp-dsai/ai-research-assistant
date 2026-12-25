# 013 · Route records with missing evidence

## 5-minute lesson

A reviewer asks for the result reported by two fictional papers. Paper A has a cleaned excerpt, “Recall improved.” Paper B has only a page number and a blank excerpt.

Give each record to a [RunnableBranch](https://reference.langchain.com/python/langchain-core/runnables/branch/RunnableBranch). It chooses one action per record. For A, it calls a function that quotes the text. For B, it returns “No evidence available.” The quoting function never sees B.

**Quick check** — What happens if B's excerpt changes to “Recall fell.”?
**Answer** — B goes to the quoting function. The rule checks whether text exists, regardless of what the paper found.

## What you'll practice

Run a local Python script in your terminal and compare a quote with a missing-evidence message. All examples use fictional data and make no service calls.

## Why it matters

For `{"source": "paper-b", "clean_excerpt": ""}`, a Python `if` can check for blank text and return “No evidence available.” That's enough inside a single function.

For the same record, `RunnableBranch` returns the same message. Choose it when the decision itself needs to fit into a chain. For instance, you can put it after Exercise 012's cleanup with `build_record_chain() | router`. Cleanup adds `clean_excerpt`, then the router decides whether to quote it. If you later replace the quoting step with a model, the blank record skips that request. Running both paths in parallel would still make the request.

## Your task

**What you’ll write** in `src/exercise/exercise_13/solution.py`

- `is_missing(record)` checks the cleaned text.
- `quote_excerpt(record)` labels a quote with its source.
- `build_router(quote)` chooses between a fixed message and the supplied quoting function.
- `main()` runs two local examples and prints the results.

Start with an empty file. Type the Python blocks in order. The examples supply their own records, so you need no earlier exercise files, account or model.

1. **Import the branch**

   **Why this step** — Each record should trigger exactly one action.

   👉 **Action** — Create `src/exercise/exercise_13/solution.py` and type this at the top.

   ~~~python
   from langchain_core.runnables import RunnableBranch
   ~~~

   **How it works** — [RunnableBranch](https://reference.langchain.com/python/langchain-core/runnables/branch/RunnableBranch) is a LangChain step that chooses an action when it receives input. You'll give it a rule and two actions in Step 4.

   **Expected result** — Python knows the name `RunnableBranch`.

2. **Check for missing text**

   **Why this step** — A record can have a source and still contain nothing to quote.

   👉 **Action** — Leave two blank lines below the import in `solution.py` and add this function.

   ~~~python
   def is_missing(record):
       text = record.get("clean_excerpt") or ""
       return text.strip() == ""
   ~~~

   **How it works** — Expect a dictionary with a source and an optional `clean_excerpt` containing a string or `None`. [dict.get](https://docs.python.org/3/library/stdtypes.html#dict.get) returns the field's value or `None` if the key is absent. [or](https://docs.python.org/3/library/stdtypes.html#boolean-operations-and-or-not) supplies an empty string for `None` or `""`. [str.strip](https://docs.python.org/3/library/stdtypes.html#str.strip) removes surrounding whitespace for the comparison. The record keeps its original text. We only check for available text here. A reviewer still needs to decide whether it answers the question.

   **Expected result** — Missing keys, `None`, `""` and `" \t\n"` give `True`. Even a single visible character gives `False`.

3. **Label a quote**

   **Why this step** — The reviewer needs to see which paper supplied the words.

   👉 **Action** — Append this function below `is_missing()` in `solution.py`, leaving two blank lines.

   ~~~python
   def quote_excerpt(record):
       return f'{record["source"]}: "{record["clean_excerpt"]}"'
   ~~~

   **How it works** — The [formatted string](https://docs.python.org/3/tutorial/inputoutput.html#formatted-string-literals) inserts both dictionary values and keeps the double quotes around the original text. This function expects both keys. The router will keep missing excerpts out of it.

   **Expected result** — For source `paper-a` and text `Recall improved.`, the function returns `paper-a: "Recall improved."`.

4. **Choose which action runs**

   **Why this step** — We need to skip the quoting function entirely when the cleaned text is missing.

   👉 **Action** — Append this function below `quote_excerpt()` in `solution.py`, leaving two blank lines.

   ~~~python
   def build_router(quote):
       return RunnableBranch(
           (is_missing, lambda record: "No evidence available."),
           quote,
       )
   ~~~

   **How it works** — Pass the functions themselves. Calling them here would run them before a record arrives. The [branch constructor](https://reference.langchain.com/python/langchain-core/runnables/branch/RunnableBranch) wraps ordinary functions as Runnable steps. Its first argument pairs a condition with an action. When `is_missing` returns `True`, the [lambda](https://docs.python.org/3/tutorial/controlflow.html#lambda-expressions) receives the record and returns the same message every time.

   The last argument is the default action. If no condition matches, LangChain passes the whole record to `quote` and returns its result unchanged. Passing `quote` in lets you swap the action without editing the rule. With several pairs, the first true condition wins.

   **Expected result** — `build_router(quote_excerpt)` returns a `RunnableBranch` without quoting anything.

5. **Try both paths**

   **Why this step** — Running the same router twice lets you see which action each record takes.

   👉 **Action** — Append this below `build_router()` in `solution.py`, leaving two blank lines. Start the final `if` at the left edge.

   ~~~python
   def main():
       router = build_router(quote_excerpt)
       present = {"source": "paper-a", "clean_excerpt": "Recall improved."}
       blank = {"source": "paper-b", "clean_excerpt": ""}
       print(router.invoke(present))
       print(router.invoke(blank))


   if __name__ == "__main__":
       main()
   ~~~

   **How it works** — Each [invoke](https://reference.langchain.com/python/langchain-core/runnables/base/Runnable/invoke) call gives the router one dictionary and returns the selected action's result. [print](https://docs.python.org/3/library/functions.html#print) writes that string on its own line. The [entry point](https://docs.python.org/3/library/__main__.html#idiomatic-usage) runs `main()` when you launch the script and keeps imports quiet.

   **Expected result** — The first call uses `quote_excerpt`. The second returns the fixed message.

6. **Run the example**

   **Why this step** — You can now compare both answers in the terminal.

   👉 **Action** — Run this from the project root.

   ~~~sh
   uv run --locked python src/exercise/exercise_13/solution.py
   ~~~

   **How it works** — [uv run](https://docs.astral.sh/uv/reference/cli/#uv-run--locked) uses the project's locked dependencies and Python runs the entry point.

   **Expected result** — Only the first line contains a quote.

   ~~~text
   paper-a: "Recall improved."
   No evidence available.
   ~~~

7. **Check which function ran**

   **Why this step** — A script could print the right message even if it tried to quote a blank record first.

   👉 **Action** — Run this from the project root.

   ~~~sh
   uv run --locked python -m pytest -qx --tb=short --show-capture=no src/exercise/exercise_13
   ~~~

   **How it works** — [pytest](https://docs.pytest.org/en/stable/how-to/usage.html) checks the helpers and the script. It also supplies a replacement quoting function that records each call. Blank records should make zero calls and a usable record should make exactly one. If a check fails, use the step number in the first failure to find the block to review.

   **Expected result** — Look for this passing count. The elapsed time can vary.

   ~~~text
   12 passed
   ~~~
