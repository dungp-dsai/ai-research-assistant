# 008 · Validate structured findings with Pydantic

## 5-minute lesson

A paper review table needs a participant count and a short quote from the abstract. A model reply might contain this JSON, a text format that names each value.

```json
{"sample_size": 24, "evidence": "The study enrolled 24 volunteers."}
```

A **schema** describes which fields a record needs and what values those fields can hold. Pydantic checks the JSON against your schema and creates a Python object. The app can read `finding.sample_size` as the integer `24` and display `finding.evidence` beside it. When the abstract gives no count, JSON `null` represents an unknown count and becomes Python `None`. [Pydantic models](https://pydantic.dev/docs/validation/latest/concepts/models/)

**Quick check** — What happens if the reply changes `24` to `"24"`?

**Answer** — This exercise rejects it. The quotes make it a string, and the schema requires a number or `null`.

## What you'll practice

Define a Pydantic model, validate JSON extracted from a LangChain reply, and display useful details when validation fails. The script runs locally with sample replies.

## Why it matters

In Exercise 007, `StrOutputParser` could extract a reply such as `Answer: 24 volunteers.` for a person to read. If the next step sorts studies by sample size and displays a quote beside each one, it needs separate fields with predictable types. A Pydantic model lets you define those rules in one place.

Here you validate JSON already received as text. When using a compatible live chat model, LangChain also offers `with_structured_output()` to request a schema as part of the model call. In either case, checking the field types leaves the separate task of verifying the quote and count against the paper. [LangChain model structured output](https://docs.langchain.com/oss/python/langchain/models#structured-output)

## Your task

**What you’ll write** in `src/exercise/exercise_8/solution.py`

- `StudyFinding` defines a participant count and its evidence.
- `parse_finding()` turns one reply into a validated finding.
- `main()` displays two valid findings and two rejected replies.

Type the Python blocks in order into the same file. The project’s locked dependencies already include Pydantic v2.

1. **Import the message, parser, and schema tools**

   **Why this step** — We need to create sample replies, extract their text, and check it against a schema.

   👉 **Action** — Create `src/exercise/exercise_8/solution.py` and type this at the top.

   ```python
   from langchain.messages import AIMessage
   from langchain_core.output_parsers import StrOutputParser
   from pydantic import BaseModel, ConfigDict, Field, ValidationError
   ```

   **How it works** — `AIMessage` holds a sample reply. `StrOutputParser` extracts a string. `BaseModel` supplies validation, `ConfigDict` sets rules for the model, and `Field` sets rules for a field. Pydantic raises `ValidationError` when validation fails. [LangChain messages](https://docs.langchain.com/oss/python/langchain/messages#ai-message), [StrOutputParser](https://reference.langchain.com/python/langchain-core/output_parsers/string/StrOutputParser), [Pydantic models](https://pydantic.dev/docs/validation/latest/concepts/models/), [Pydantic configuration](https://pydantic.dev/docs/validation/latest/api/pydantic/config/), [Pydantic fields](https://pydantic.dev/docs/validation/latest/concepts/fields/), [Pydantic errors](https://pydantic.dev/docs/validation/latest/errors/errors/)

   **Expected result** — The imported names are available in `solution.py`.

2. **Define the rules for a finding**

   **Why this step** — Every row in the review table needs a count field and a piece of evidence.

   👉 **Action** — In `solution.py`, add this below the imports.

   ```python
   class StudyFinding(BaseModel):
       model_config = ConfigDict(strict=True, extra="forbid")

       sample_size: int | None = Field(gt=0)
       evidence: str = Field(min_length=1, pattern=r"\S")
   ```

   **How it works** — `strict=True` keeps a string such as `"24"` or a boolean such as `true` from being converted into an integer. `extra="forbid"` rejects unexpected keys. The count must be greater than zero when present. The `| None` allows JSON `null`, and the field is required because it has no default. The evidence must contain a character that is neither a space nor other whitespace, which is what `\S` checks. [Strict mode](https://pydantic.dev/docs/validation/latest/concepts/strict_mode/), [Field constraints](https://pydantic.dev/docs/validation/latest/concepts/fields/)

   **Expected result** — A positive integer or explicit `null` is accepted as the count. Missing fields, zero or negative counts, blank evidence, and extra fields are rejected.

3. **Validate one reply**

   **Why this step** — The rest of the app should receive a finding only after the reply passes the schema.

   👉 **Action** — In `solution.py`, add this below `StudyFinding`.

   ```python
   def parse_finding(message: AIMessage) -> StudyFinding:
       text = StrOutputParser().invoke(message)
       return StudyFinding.model_validate_json(text)
   ```

   **How it works** — `invoke(message)` extracts the text, including text spread across multiple blocks. `model_validate_json(text)` reads that text as JSON, checks each field and returns a `StudyFinding`. It raises `ValidationError` for malformed JSON, including empty or cut-off text, or for data that breaks the schema. [StrOutputParser usage](https://reference.langchain.com/python/langchain-core/output_parsers/string/StrOutputParser), [model_validate_json](https://pydantic.dev/docs/validation/latest/api/pydantic/base_model/#pydantic.BaseModel.model_validate_json)

   **Expected result** — A valid reply gives you an object with `sample_size` and `evidence` attributes. An invalid reply raises an error that the next step handles.

4. **Display findings and validation errors**

   **Why this step** — One rejected reply should leave the app free to review the next one.

   👉 **Action** — In `solution.py`, add this below `parse_finding()`. Start `def main()` and the final `if` at the left edge.

   ```python
   def main():
       replies = [
           AIMessage(content='{"sample_size": 24, "evidence": "The study enrolled 24 volunteers."}'),
           AIMessage(content='{"sample_size": "24", "evidence": "Volunteers completed a survey."}'),
           AIMessage(content='{"sample_size": 12'),
           AIMessage(content='{"sample_size": null, "evidence": "Volunteers completed a survey."}'),
       ]

       for reply in replies:
           try:
               finding = parse_finding(reply)
           except ValidationError as error:
               issue = error.errors()[0]
               field = ".".join(str(part) for part in issue["loc"]) or "reply"
               print(f"Rejected {field} ({issue['type']}).")
           else:
               count = finding.sample_size
               print(f"Sample size: {count if count is not None else 'Not stated'}")
               print(f"Evidence: {finding.evidence}")


   if __name__ == "__main__":
       main()
   ```

   **How it works** — `error.errors()` lists the problems. The first entry has a location in `loc` and an error code in `type`. A field error names the field. A JSON error has an empty location, so the demo labels it `reply`. After printing either a finding or an error, the loop moves to the next reply. The final `if` runs the demo only when you execute the file. [Pydantic error details](https://pydantic.dev/docs/validation/latest/errors/errors/)

   **Expected result** — The valid count and the final unknown count both print, with the two rejections between them. Importing the file is quiet.

5. **Run the example**

   **Why this step** — The output shows the difference between an unknown count and a reply that failed validation.

   👉 **Action** — From the repository root, run this command.

   ```sh
   uv run --locked python src/exercise/exercise_8/solution.py
   ```

   **How it works** — The script uses the locked dependencies to validate the four local sample replies in order.

   **Expected result** — You should see these lines.

   ```text
   Sample size: 24
   Evidence: The study enrolled 24 volunteers.
   Rejected sample_size (int_type).
   Rejected reply (json_invalid).
   Sample size: Not stated
   Evidence: Volunteers completed a survey.
   ```

6. **Run the tests**

   **Why this step** — The checks try new replies and confirm the schema holds outside the demo.

   👉 **Action** — From the repository root, run this command.

   ```sh
   uv run --locked python -m pytest -qx --tb=short --show-capture=no src/exercise/exercise_8
   ```

   **How it works** — pytest stops at the first failure and reports the step and input to review.

   **Expected result** — The summary reports `12 passed`.
