from pathlib import Path
from langchain_google_genai import ChatGoogleGenerativeAI

def ask(model: ChatGoogleGenerativeAI, abstract_path: Path, question: str):
    try:
        with abstract_path.open("r") as f:
            abstract = f.read()
    except FileNotFoundError as e:
        raise
