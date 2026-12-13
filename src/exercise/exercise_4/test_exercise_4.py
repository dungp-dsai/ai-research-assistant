import pytest
from langchain_core.prompts import PromptTemplate


def test_returns_a_reusable_plain_text_template(solution):
    prompt = solution.build_prompt("Use the paper only.")
    assert isinstance(prompt, PromptTemplate)
    assert sorted(prompt.input_variables) == ["abstract", "question"]
    for abstract, question in [
        ("N = 200", "Size?"),
        ("N = 200", "Model?"),
        ("N = 19", "Size?"),
    ]:
        expected = f"Use the paper only.\nAbstract: {abstract}\nQuestion: {question}"
        assert prompt.format(abstract=abstract, question=question) == expected
        assert (
            prompt.invoke({"abstract": abstract, "question": question}).to_string()
            == expected
        )


def test_rule_changes_are_isolated_and_all_fields_remain_literal(solution):
    values = {"abstract": "Résumé: {question}\nN = 5", "question": "What is {N}?"}
    suffix = "\nAbstract: Résumé: {question}\nN = 5\nQuestion: What is {N}?"
    first = solution.build_prompt('If missing, say "Unknown".')
    revised = solution.build_prompt('Say "{missing}" for gaps in {abstract}.')
    assert (
        revised.format(**values) == 'Say "{missing}" for gaps in {abstract}.' + suffix
    )
    assert first.format(**values) == 'If missing, say "Unknown".' + suffix


@pytest.mark.parametrize(
    "incomplete",
    [{}, {"question": "Which model?"}, {"abstract": "N = 9"}],
    ids=["both-missing", "missing-abstract", "missing-question"],
)
def test_missing_fields_are_caught_before_inference(solution, incomplete):
    prompt = solution.build_prompt("Use only the abstract.")
    with pytest.raises(KeyError):
        prompt.invoke(incomplete)
