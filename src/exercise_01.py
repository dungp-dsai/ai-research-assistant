from pathlib import Path
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite", 
    project="my-gpu-project-513921", 
    vertexai=True
)

file_path = Path("data/abstract.txt")

with file_path.open("r") as f:
    abstract = f.read()

response = llm.invoke(f"Tell me what is the objective of the research: {abstract}")
print(response.content[0]['text'])

response = llm.invoke(f"Tell me what is the limitation: {abstract}")
print(response.content[0]['text'])

print(response.text)

print(response)