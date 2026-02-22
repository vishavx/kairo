from app.prompts.prompt1 import PROMPT_1
from app.prompts.schemas import WarmUpResponse
from app.llm.openai_client import get_chat_model


def run_prompt1(user_message: str) -> WarmUpResponse:
    model = get_chat_model()

    chain = PROMPT_1 | model.with_structured_output(WarmUpResponse)

    return chain.invoke({"user_message": user_message})
