# 004 · Reuse one plain-text prompt

## Why

The assistant screens hundreds of abstracts. A reviewer changes the missing-evidence rule from “Unknown” to “Not stated.” A reusable prompt lets the reviewer preview that change across papers before paying for any model calls.

## Your task

1. Create `src/exercise/exercise_4/solution.py` with `build_prompt(rule)`. The rule is a string supplied by the reviewer.
2. Return a reusable LangChain `PromptTemplate` with exactly two required inputs, `abstract` and `question`. With both strings present, the rendered text must have this format, with no trailing newline.

   ```text
   <rule>
   Abstract: <abstract>
   Question: <question>
   ```

3. Preserve all three values literally, even braces and line breaks. A missing input must raise `KeyError`. New rules and later renders must leave earlier templates unchanged. This is a preview only, with no model calls.

## Check

```sh
uv run --locked python -m pytest -qx src/exercise/exercise_4
```
