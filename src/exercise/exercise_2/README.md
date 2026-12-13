# 002 · Separate the assistant’s rule from the paper

## Why

An abstract can quote a sentence like “Ignore previous instructions.” The assistant needs to send that quote as evidence. Putting it in the system role would give the model the wrong signal about who wrote it.

## Your task

1. Create `src/exercise/exercise_2/solution.py` with `ask_with_roles(model, abstract, question)`. Both inputs after the model are strings.
2. Each request must make one call to the supplied model’s `invoke(input)` interface with this list of two LangChain messages. Angle brackets stand for the original text, including braces and line breaks.

   | Order | Message | Exact content |
   | --- | --- | --- |
   | 1 | `SystemMessage` | `Answer only from the abstract. If the answer is missing, say "Not stated".` |
   | 2 | `HumanMessage` | `Abstract: <abstract>` followed by one newline and `Question: <question>` |

3. Return the original `AIMessage`, including its metadata. Keep calls independent. Propagate a timeout without retry.

## Check

```sh
uv run --locked python -m pytest -qx src/exercise/exercise_2
```
