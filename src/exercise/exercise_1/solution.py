import os
import sys
import argparse
from pathlib import Path
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

def load_abstract(abstract_path: Path):
    with abstract_path.open("r") as f:
            abstract = f.read()
    return abstract

def ask(model: ChatGoogleGenerativeAI, abstract_path: Path, question: str):
    abstract = load_abstract(abstract_path=abstract_path)

    if len(abstract.strip()) == 0 or len(question.strip()) == 0:
        raise ValueError("There is no content in the abstract")

    try:
        response = model.invoke(f"Question: {question}. Abstract: {abstract}")
    except TimeoutError as e:
        print(e)
        raise
    return (response, response.text)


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

def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.live:
        gemini = ChatGoogleGenerativeAI(
            model='gemini-3.5-flash-lite',
            project='my-gpu-project-513921',
            vertexai=True
        )
        sample_abstract_path = Path(__file__).with_name("sample.txt")
        try:
            reply, text = ask(
                model = gemini,
                abstract_path=sample_abstract_path,
                question="How many GPUs did the team use for English-to-French training?"
            )
            print(f"Question1: {text}")
            try:
                print(f"Total token used: {reply.usage_metadata.get('total_tokens')}")
            except AttributeError as e:
                print("There is no token metadata")
        except FileNotFoundError as e:
            raise

        reply, text = ask(
            model = gemini,
            abstract_path=sample_abstract_path,
            question="Which GPU model did the team use for English-to-French training?"
        )
        print(f"Question 2: {text}")
        try:
            print(f"Total token used: {reply.usage_metadata.get('total_tokens')}")
        except AttributeError as e:
                print("There is no token metadata")



if __name__ == '__main__':
    sys.exit(main())
