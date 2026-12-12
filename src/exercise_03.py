from pathlib import Path
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.messages import HumanMessage, SystemMessage, AIMessage

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    project="my-gpu-project-513921",
    vertexai=True
)


abstract_path = Path("data/abstract.txt")

with abstract_path.open("r") as f:
    abstract = f.read()

system_message = SystemMessage(f"You are an AI research asssitant, only answer what is from the provided abstract. Say explicitly if something thats not from the abstract.")
messages = [system_message]

while True:
    text = input(">> ")
    if text == 'q':
        break
    human_message = HumanMessage(text + f"Abstract: {abstract}")
    messages.append(human_message)
    response = llm.invoke(messages)
    print(f'>> {response.text}')
    messages.append(response)
