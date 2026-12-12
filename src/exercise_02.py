from pathlib import Path
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.messages import HumanMessage, AIMessage, SystemMessage

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    project="my-gpu-project-513921",
    vertexai=True,
)

abstract_path = Path("data/abstract.txt")

with abstract_path.open("r") as f:
    abstract = f.read()

system_message = SystemMessage(f"You are an AI research asssitant, only answer what is from the provided abstract. Say explicitly if something thats not from the abstract. Abstract: {abstract}")
human_message = HumanMessage("Which programming languages did the study cover?")

messages = [system_message, human_message]

response = llm.invoke(messages)

print(response)
print(type(response))
print(response.text)

human_message_2 = HumanMessage("What was the model's name?")
response_2 = llm.invoke([system_message, human_message_2])
print(response_2.text)