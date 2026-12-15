from langchain.messages import AIMessage
from langchain_core.output_parsers import StrOutputParser

def parse_answer(message: AIMessage):
    text = StrOutputParser().invoke(message).strip()
    if not text:
        raise ValueError("Empty response.")

    label, _, answer = text.partition(":")
    answer = answer.strip()
    if label != "Answer" or not answer or len(text.splitlines()) != 1:
        raise ValueError("Expected one line in the form 'Answer: <text>'.")

    return answer

def main():
    replies = [
        AIMessage(content="Answer: 24 volunteers."),
        AIMessage(content=" "),
        AIMessage(content="The study enrolled 24 volunteers."),
        AIMessage(content="Answer: Not stated."),
    ]
    
    for reply in replies: 
        try:
            answer = parse_answer(reply)
        except ValueError as error:
            print(f"Cannot display answer: {error}")
        else:
            print(answer)

if __name__ == '__main__':
    main()