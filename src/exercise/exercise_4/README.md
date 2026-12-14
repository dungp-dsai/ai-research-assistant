# 004 · Reuse a text prompt across papers

## 5-minute lesson

How can you ask the same question about two papers and keep the same instructions?

In earlier exercises, you could see which messages went to Gemini. Here you'll preview the exact text before sending anything. A **template** is a reusable layout. It has **placeholders**, such as `{abstract}`, which mark where values go. **Rendering** fills those slots to produce a finished string. LangChain's [`PromptTemplate`](https://reference.langchain.com/python/langchain-core/prompts/prompt/PromptTemplate) does the filling for you.

Imagine the research assistant is screening two fictional papers for the number of teams. The reviewer fixes the rule once when creating the template. The abstract and question are supplied each time the template renders.

```text
If the abstract omits the answer, say "Not stated".
Abstract: {abstract}
Question: {question}
```

Render it for Paper A and you get this prompt.

```text
If the abstract omits the answer, say "Not stated".
Abstract: Eight teams took part in the study.
Question: How many teams took part?
```

Render the **same template** for Paper B with the same question. Only the abstract line changes.

```text
If the abstract omits the answer, say "Not stated".
Abstract: The study lasted six weeks.
Question: How many teams took part?
```

Both previews are text you could send to a model later. The second preview still asks the question even though Paper B gives no team count. The rule tells the model how to handle that case.

**Quick check** — Paper B's abstract quotes the literal text `{question}`. What will appear inside the abstract in the preview?

**Answer** — The literal text `{question}` stays there. The renderer fills the slots in the template and inserts the supplied abstract as text.

## What you'll practice

Build one plain-text prompt template, then print two previews from it. Check which line changes when you switch papers.

## Why it matters

A reviewer updates the rule for screening the two papers. Prompts should now say “Not stated” when a paper leaves out the team count.

**Without a shared template**

The assistant keeps a separate prompt for each paper. The reviewer edits Paper A’s prompt and overlooks the other copy. The preview for Paper A says “Not stated,” while the preview for Paper B still says “Unknown.”

**With a shared template**

The assistant stores the layout in one place and builds a template with the revised rule. It renders that template once per paper. Both previews now say “Not stated,” and each still contains its own abstract.

The reviewer can confirm that the whole batch will use the new rule before submitting any prompts.

## Your task

1. The prompt preview needs its own place in the project.

   👉 **Action** — Create `src/exercise/exercise_4/solution.py`.

   **Expected result** — The file exists at that path.

2. A reviewer should choose the rule once and reuse the layout across papers.

   👉 **Action** — Define `build_prompt(rule)` in `solution.py`. It takes the reviewer's rule as a string.

   **Expected result** — Calling it returns a LangChain `PromptTemplate` with exactly two required string inputs, `abstract` and `question`.

3. Reviewers need to see the exact text that would go to a model.

   👉 **Action** — In `build_prompt(rule)`, configure the returned `PromptTemplate` with this layout. Bind `rule` when you build the template. Leave `abstract` and `question` for the caller to supply when rendering.

   ```text
   <rule>
   Abstract: <abstract>
   Question: <question>
   ```

   **Expected result** — With rule `Use only the abstract.`, abstract `Eight teams took part.` and question `How many teams?`, both `.format(...)` and `.invoke(...).to_string()` produce exactly this text.

   ```text
   Use only the abstract.
   Abstract: Eight teams took part.
   Question: How many teams?
   ```

   The string ends at `?`. The template adds only the two separator line breaks. Any line breaks supplied in the inputs stay in place.

4. A paper or rule can contain characters that look like template syntax.

   👉 **Action** — In `build_prompt(rule)`, treat `rule`, `abstract` and `question` as text values. Build the template so it preserves their spaces, tabs, line breaks, Unicode and braces.

   **Expected result** — If the rule is `Keep {abstract} as written.`, the first line still says `Keep {abstract} as written.` after rendering. If the question is `""`, the output ends with `Question: ` including the space. Empty strings are also valid for the rule and abstract.

5. An omitted field leaves the model without evidence or a question.

   👉 **Action** — In `build_prompt(rule)`, keep both `abstract` and `question` required. Leave both without defaults so LangChain can report a missing input.

   **Expected result** — If you render with only `abstract="Eight teams took part."`, both `.format(...)` and `.invoke(...)` raise `KeyError` for the missing question. The same applies if the abstract is missing or both inputs are missing. Passing `question=""` counts as supplying the question.

6. Different batches may use different rules.

   👉 **Action** — In `build_prompt(rule)`, give each returned template its own rule. Try rendering one template with two different questions, then build a new template with a different rule.

   **Expected result** — Reusing a template updates the fields you supply on each render. Earlier rendered strings stay intact, and the first template keeps its own rule after you build the second.

7. The preview should run locally even before you configure a model.

   👉 **Action** — Define `main()` in `solution.py`. Call `build_prompt` once with the rule below. Reuse the returned template to print both prompts when the file runs as a script. Either rendering interface is fine. Keep the exercise free of model calls.

   - **Rule** — `If the abstract omits the answer, say "Not stated".`
   - **Paper A abstract** — `Eight teams took part in the study.`
   - **Paper B abstract** — `The study lasted six weeks.`
   - **Question for both papers** — `How many teams took part?`

   **Expected result** — The script prints two full prompts in order, Paper A then Paper B. Labels or blank lines between them are optional. Importing the file produces no output.

8. Seeing both previews together makes it easy to spot unintended changes.

   👉 **Action** — Run the preview from the project root. It needs no credentials. Then change Paper B's question to “How long did it last?” and run it again.

   ```sh
   uv run --locked python src/exercise/exercise_4/solution.py
   ```

   **Expected result** — On the first run, only the abstract differs between the two previews. On the second run, Paper B's question changes and Paper A's preview stays the same. Restore the original question before checking your work.

When you're ready, run this from the project root to check your work.

```sh
uv run --locked python -m pytest -qx --tb=short --show-capture=no src/exercise/exercise_4
```
