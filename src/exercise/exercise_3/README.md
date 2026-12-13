# 003 · Keep context for a follow-up

## Why

A researcher gets “62% and 78%” and asks “How many percentage points did it improve?” The follow-up needs the earlier answer. A different researcher opening a new paper must start with a clean conversation.

## Your task

1. Create `src/exercise/exercise_3/solution.py` with `ask_follow_up(model, abstract, question, follow_up)`. The last three inputs are strings.
2. Send two requests through the supplied model’s `invoke(input)` interface. The first list contains a `SystemMessage` with `Answer only from the abstract. If the answer is missing, say "Not stated".` and a `HumanMessage` with `Abstract: <abstract>`, one newline, then `Question: <question>`.
3. The second list must contain that conversation in order, including the complete first `AIMessage`, followed by a `HumanMessage` containing only the follow-up text. Keep each session independent.
4. Return `(first_reply, second_reply)` as the original messages. A timeout on either turn must propagate immediately, with no further calls.

## Check

```sh
uv run --locked python -m pytest -qx src/exercise/exercise_3
```
