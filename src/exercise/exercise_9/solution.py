from langchain.messages import AIMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompt_values import ChatPromptValue
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda

def build_chain(model):
    prompt = ChatPromptTemplate(
        [
            ("system", "Answer the question using only the abstract."),
            ("human", "Abstract: {abstract}\nQuestion: {question}"),
        ]
    )
    return prompt | model | StrOutputParser()

def preview_reply(prompt_value: ChatPromptValue):
    messages = prompt_value.to_messages()
    request = messages[-1].content
    return AIMessage(content=f"Preview of request:\n{request}")

def main():
    chain = build_chain(RunnableLambda(preview_reply))
    first = {
        "abstract": "The study enrolled 24 volunteers.",
        "question": "How many people joined?",
    }
    second = {
        "abstract": "The follow-up lasted six weeks.",
        "question": "How long was the follow-up?",
    }
    print("Single request")
    print(chain.invoke(first))
    print("\nBatch of two requests")
    for reply in chain.batch([first, second]):
        print(reply)

if __name__ == "__main__":
    main()