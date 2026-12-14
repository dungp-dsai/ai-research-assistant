import sys
from langchain_core.prompts import PromptTemplate

def build_prompt(rule: str):
    prompt_template = PromptTemplate.from_template(
        "{rule}\nAbstract: {abstract}\nQuestion: {question}",
        partial_variables={"rule": rule}
    )
    return prompt_template

def main():
    rule = 'If the abstract omits the answer, say "Not stated".'
    prompt_template = build_prompt(
        rule=rule
    )
    abstract_a = 'Eight teams took part in the study.'
    abstract_b = 'The study lasted six weeks.'
    question = 'How many teams took part?'
    prompt_a = prompt_template.format(abstract=abstract_a, question=question)
    print(f"Paper A: {prompt_a}")

    prompt_b = prompt_template.invoke({"abstract": abstract_b, "question": question}).to_string()
    print(f"Paper B: {prompt_b}")

if __name__ == '__main__':
    sys.exit(main())