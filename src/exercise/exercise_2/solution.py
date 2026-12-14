import sys
import argparse
from pathlib import Path
from langchain.messages import SystemMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI

def ask_with_roles(model: ChatGoogleGenerativeAI, abstract: str, question: str):
    system_message = SystemMessage('Answer only from the abstract. If the answer is missing, say "Not stated".')
    human_message = HumanMessage(
        f'''Abstract: {abstract}\nQuestion: {question}'''
    )
    return model.invoke([system_message, human_message])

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
        file_path = Path(__file__).with_name("sample.txt")
        file = load_file(file_path)

        gemini = ChatGoogleGenerativeAI(
            model='gemini-3.5-flash-lite',
            project='my-gpu-project-513921',
            vertexai=True
        )

        response_1 = ask_with_roles(
            model=gemini,
            abstract=file,
            question="How many GPUs did the team use for English-to-French training?"
        )

        response_2 = ask_with_roles(
            model=gemini,
            abstract=file,
            question="Which GPU model did the team use for English-to-French training?"
        )

        print(f"Question 1's answer: {response_1.text}")
        print(f"Question 2's answer: {response_2.text}")



if __name__ == '__main__':
    sys.exit(main())

