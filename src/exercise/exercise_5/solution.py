from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.prompts import ChatPromptTemplate

def build_prompt():
    return ChatPromptTemplate(
        [
            ("system", 'Answer only from the abstract. If the answer is missing, say "Not stated".'),
            ("human", "Abstract: {abstract}\nQuestion: {question}")
        ]
    )

class Preview:
    def invoke(self, messages: list[BaseMessage]):
        for message in messages:
            print(message.type.title())
            print(message.content)
        return AIMessage(content="Preivew complete.")

def ask(model: Preview, prompt: ChatPromptTemplate, abstract, question):
    messages = prompt.format_messages(abstract=abstract, question=question)
    return model.invoke(messages)


def main():
    model = Preview()
    prompt = build_prompt()
    abstract = "We used 200 questions."

    ask(model, prompt, abstract, "How many questions were evaluated?")
    print()
    ask(model, prompt, abstract, "Which model was used?")

if __name__ == "__main__":
    main()