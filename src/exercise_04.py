from langchain_core.messages import system
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from pathlib import Path
from langchain.messages import HumanMessage, SystemMessage

file_path = Path("data/abstract.txt")

with file_path.open("r") as f:
    abstract = f.read()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    project="my-gpu-project-513921",
    vertexai=True
)

system_message = SystemMessage("You are a research assistant. Only provide answer from what is provided")

prompt = PromptTemplate.from_template("Given the abstract: {abstract}. Answer my question: {question}")
human_message = prompt.format(abstract=abstract, question="How many questions were evaluated?")
print(f"Human Message 1: {human_message}")

human_message_2 = prompt.format(abstract=abstract, question="What was the model's name?")

print(f"Human Message 2: {human_message_2}")

response = llm.invoke([system_message, human_message])
print(f"AI Response: {response.text}")

response2 = llm.invoke([system_message, human_message_2])
print(f"AI Response: {response2.text}")