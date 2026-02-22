import os
from openai import OpenAI
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# def call_llm(prompt: str) -> str:
#     response = client.chat.completions.create(
#         model="gpt-4o-mini",
#         messages=[
#             {"role": "system", "content": "You are a precise and reliable classification engine."},
#             {"role": "user", "content": prompt}
#         ],
#         temperature=0.0
#     )
#     return response.choices[0].message.content.strip()

def call_llm():
    return ChatOpenAI(model="gpt-4o-mini", temperature=0.0)


def get_chat_model():
    return ChatOpenAI(model="gpt-4o-mini", temperature=0.7)


def run_chat(messages: list[dict]) -> str:
    model = get_chat_model()
    response = model.invoke(messages)
    return response.content