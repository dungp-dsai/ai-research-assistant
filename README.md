# AI Research Assistant

Practice building an assistant that answers questions from papers and produces reports with citations. The [learning plan](langchain_learning_plan.md) goes from local Python development to an AWS deployment rehearsal with Floci.

1. Start at [001 · Chat models](src/exercise/exercise_1/README.md) or resume at the first unchecked item in the plan.
2. Create `solution.py` beside that exercise’s README. Keep the supplied tests unchanged.
3. Run the command in the brief from the repository root with [uv](https://docs.astral.sh/uv/). For exercise 001, run

   ```sh
   uv run --locked python -m pytest -qx src/exercise/exercise_1
   ```

The first five exercises have offline checks. Live Gemini demos use Vertex AI credentials. Use the [`$generate-exercise` skill](.agents/skills/generate-exercise/SKILL.md) to create or improve an exercise.
