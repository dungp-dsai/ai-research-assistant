import sys
import argparse
from pathlib import Path
from langchain.messages import SystemMessage, HumanMessage
from langchain_core.messages import human
from langchain_google_genai import ChatGoogleGenerativeAI

def ask_follow_up(
    model: ChatGoogleGenerativeAI, 
    abstract: str, question: str, 
    follow_up: str
):
    system_message = SystemMessage('Answer only from the abstract. If the answer is missing, say "Not stated".')
    human_message = HumanMessage(f'''Abstract: {abstract}\nQuestion: {question}''')
    first_reply = model.invoke(
        [system_message, human_message]
    )
    follow_up_message = HumanMessage(follow_up)
    second_reply = model.invoke(
        [system_message, human_message, first_reply, follow_up_message]
    )
    return (first_reply, second_reply)

def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="my-tool",
        description="A clean CLI boilerplate using argparse.",
    )

    parser.add_argument(
        "-l", "--live",
        action="store_true",
        help="Execute live LLM call to test",
    )
    return parser.parse_args(argv)

def load_file(file_path: Path):
    with file_path.open("r") as f:
        file = f.read()
    return file

def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.live:
        try:
            file_path = Path(__file__).with_name("sample.txt")
            abstract = load_file(file_path)
            gemini = ChatGoogleGenerativeAI(
                model='gemini-3.5-flash-lite',
                project='my-gpu-project-513921',
                vertexai=True
            )
            a_first_response, a_second_response = ask_follow_up(
                model=gemini,
                abstract=abstract,
                question="What BLEU score did the Transformer achieve for English-to-German translation?",
                follow_up="Was that score above or below 30 BLEU, and by how much?"
            )
            b_first_response,  b_second_response = ask_follow_up(
                model=gemini,
                abstract=abstract,
                question="What BLEU score did the Transformer achieve for English-to-French translation?",
                follow_up="Was that score above or below 30 BLEU, and by how much?"
            )
            print(f"Session A response first: {a_first_response.text}")
            print(f"Session A response second: {a_second_response.text}")
            print(f"Session B response first: {b_first_response.text}")
            print(f"Session B response second: {b_second_response.text}")

        except TimeoutError as e:
            print("Timeout error")
            return 1

if __name__ == '__main__':
    sys.exit(main())