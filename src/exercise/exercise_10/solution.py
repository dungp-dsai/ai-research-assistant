from langchain.messages import AIMessage
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompt_values import ChatPromptValue
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableLambda, RunnableSequence
import requests

def validate_request(request):
    cleaned = {}
    for field in ("abstract", "question"):
        value = request.get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} must be non-blank text.")
        cleaned[field] = value.strip()
    return cleaned

def build_chain(model):
    prompt = ChatPromptTemplate(
        [
            ("system", "Answer using only the abstract."),
            ("human", "Abstract: {abstract}\nQuestion: {question}")
        ]
    )
    return RunnableSequence(
        RunnableLambda(validate_request),
        prompt,
        model,
        StrOutputParser(),
    )

def preview_reply(prompt_value: ChatPromptValue):
    messages = prompt_value.to_messages()
    request_text = messages[-1].content
    return AIMessage(content=f"Model received:\n{request_text}")

def main():
    chain = build_chain(RunnableLambda(preview_reply))
    abstract = "The study enrolled 24 volunteers."
    requests = [
        {"abstract": abstract, "question": "  How many people joined?  "},
        {"abstract": abstract, "question": "  "},
    ]
    for request in requests:
        try:
            print(chain.invoke(request))
        except ValueError as error:
            print(f"Rejected: {error}")

if __name__ == "__main__":
    main()