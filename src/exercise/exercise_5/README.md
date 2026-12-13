# 005 · Share a chat prompt across the CLI and API

## Why

The CLI asks “How many questions were evaluated?” The API asks “Which model was used?” The sample abstract reports 200 questions but gives no model name. Both clients need the same rule for missing evidence, even when a paper quotes instructions.

## Your task

1. Create `src/exercise/exercise_5/solution.py` with `build_prompt()` and `ask(model, prompt, abstract, question)`.
2. `build_prompt()` must return a reusable LangChain `ChatPromptTemplate`. Its only required inputs are `abstract` and `question`, both strings. Omitting either must raise `KeyError`. Each render must produce these two messages in order.

   | Message | Exact content |
   | --- | --- |
   | `SystemMessage` | `Answer only from the abstract. If the answer is missing, say "Not stated".` |
   | `HumanMessage` | `Abstract: <abstract>` followed by one newline and `Question: <question>` |

3. Keep input text literal, including braces, quoted commands and newlines. Keep renders independent.
4. `ask` must send the **supplied template’s** rendered message list to the supplied model’s `invoke(input)` interface exactly once. A caller can supply another chat template with the same inputs. Return the original `AIMessage` with its metadata. Propagate rendering errors before calling the model and propagate timeouts without retry.

## Check

```sh
uv run --locked python -m pytest -qx src/exercise/exercise_5
```
