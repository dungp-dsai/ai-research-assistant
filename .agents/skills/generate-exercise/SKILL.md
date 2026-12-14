---
name: generate-exercise
description: Create, regenerate, or revise a numbered AI Research Assistant roadmap exercise under src/exercise, including its five-minute lesson, hands-on practice, and pytest checks. Use for exercise authoring requests such as “generate the next exercise” or “regenerate exercise 2”. Leave learner troubleshooting and solution writing outside this workflow.
---

# Generate an AI Research Assistant exercise

## Load the project rules

1. Read the [roadmap](../../../langchain_learning_plan.md) first. It provides the exercise IDs, topics, order and progress.
2. **Read the entire [exercise generation guide](../../../gen_excercise_principle.md) on every invocation before authoring.** Its introduction and all eight sections are part of this skill. Apply every relevant rule, including the author-only checks. Read through the final checklist even if the first read is truncated. Use the examples for teaching style and feedback, adapting their content to the selected topic.
3. Resolve links here relative to this skill directory. Run project commands from the repository root. If the guide is missing, locate it in the checkout before proceeding. The workflow below depends on the full guide.

## Select the exercise

Use the requested ID or the first unchecked numbered row in file order. Check neighboring prerequisites. When the roadmap is complete, report completion. Keep the padded ID in the title and use the unpadded number in `src/exercise/exercise_N/`.

Inspect the target directory before writing. If the README and tests already exist, link to the README unless the user requested regeneration or revision. Preserve learner files and progress. Scope revisions to the requested changes.

## Author the exercise

- **Sections 1–3**. Inspect the project and installed APIs. Choose a real research task and plan what the learner will run, change and observe. Follow the guide's setup, data, cost and authentication rules. Use Vertex AI with the learner's project and ADC for Gemini, and Floci for local AWS work.
- **Sections 4–5**. Write `README.md` first. Use the four headings in order, `5-minute lesson`, `What you'll practice`, `Why it matters` and `Your task`. Explain each reason before its highlighted action. Name the file or function where the action belongs. Put every graded behavior and edge case in a numbered step. Leave `solution.py` to the learner.
- **Sections 6–7**. Write `test_exercise_N.py` using the [shared fixtures](../../../src/exercise/conftest.py). Exercise the real APIs and runnable path, isolate external calls and verify behavior beyond the demonstration. Map requirements to checks and every possible rejection back to an explicit instruction. Make the first failure explain the step, case, expected and observed behavior, consequence and one hint.

## Verify and hand over

Complete **every check in section 8**. Use a disposable copy for the practice command, the documented pytest command and correct, incomplete and deliberately broken submissions. Test the documented alternatives, inspect the failure messages and run collection across `src/exercise`. Clean up temporary artifacts.

Link to the learner's README and report what was verified, including any live behavior still unverified. Generation alone never marks an exercise complete. Follow the guide's progress rule.
