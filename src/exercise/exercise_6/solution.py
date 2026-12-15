from langchain_core.example_selectors import BaseExampleSelector
from langchain_core.prompts import ChatPromptTemplate, FewShotChatMessagePromptTemplate


EXAMPLES = [
    {
        "topic": "sample_size",
        "abstract": "The study enrolled 24 volunteers.",
        "question": "How many volunteers were enrolled?",
        "answer": "24 volunteers.",
    },
    {
        "topic": "sample_size",
        "abstract": "Volunteers completed a survey.",
        "question": "How many volunteers participated?",
        "answer": "Not stated.",
    },
    {
        "topic": "limitations",
        "abstract": "The authors note that recruiting from one hospital limits the study.",
        "question": "What limitation did the authors report?",
        "answer": "Recruitment from one hospital.",
    },
    {
        "topic": "limitations",
        "abstract": "The authors compared two survey methods.",
        "question": "What limitation did the authors report?",
        "answer": "Not stated.",
    },
]

class TopicSelector(BaseExampleSelector):
    def __init__(self, examples):
        self.examples = list(examples)

    def add_example(self, example: dict[str, str]):
        self.examples.append(example)

    def select_examples(self, input_variables: dict[str, str]):
        topic = input_variables.get("topic")
        return [example for example in self.examples if example["topic"] == topic]

def build_prompt(selector: TopicSelector):
    example_prompt = ChatPromptTemplate(
        [
            ("human", "Abstract: {abstract}\nQuestion: {question}"),
            ("ai", "{answer}")
        ]
    )
    few_shot = FewShotChatMessagePromptTemplate(
        input_variables=["topic"],
        example_selector=selector,
        example_prompt=example_prompt
    )
    return ChatPromptTemplate(
        [
            ("system", "Answer only from the abstract for the current question. If it leaves out the answer, reply Not stated."),
            few_shot,
            ("human", "Abstract: {abstract}\nQuestion: {question}")
        ]
    )

def render_prompt(
    prompt: ChatPromptTemplate,
    topic: str,
    abstract: str,
    question: str
):
    return prompt.format_messages(topic=topic, abstract=abstract, question=question)

def main():
    prompt = build_prompt(TopicSelector(EXAMPLES))
    abstract = "The study surveyed 80 participants."
    requests = [
        ("sample_size", "How many people participated?"),
        ("limitations", "Which limitation did the authors report?"),
    ]
    for topic, question in requests:
        print(f"Topic: {topic}")
        for message in render_prompt(prompt, topic, abstract, question):
            print(f"{message.type}: {message.content}")
        print()

if __name__ == "__main__":
    main()


