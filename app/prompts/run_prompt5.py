from app.prompts.prompt5 import build_prompt5_messages
from app.prompts.schemas import LightResponseResult
from app.llm.openai_client import get_chat_model
from app.logs.logging import logger

def run_prompt5(
    *,
    intent_tags: list[str] | None,
    session_history: str | None,
    semantic_memory: str | None,
    user_message: str,
) -> LightResponseResult:
    
    # messages=newPrompt5(    
    #     intent_tags: str | None,
    #     session_history: str,
    #     semantic_memory: str,
    #     user_message: str
    #     )
    messages = build_prompt5_messages(
        intent_tags=intent_tags,
        session_history=session_history or "",
        semantic_memory=semantic_memory or "",
        user_message=user_message,
    )

    logger.info(
            f"PROMPT5 | {messages}"
        )
    
    model = get_chat_model()

    chain = model.with_structured_output(LightResponseResult)

    return chain.invoke(messages)


    # chain = PROMPT_5 | model.with_structured_output(LightResponseResult)

    # return chain.invoke(
    #     {
    #         "intent_tags": intent_tags or "None",
    #         "session_history": session_history or "None",
    #         "semantic_memory": semantic_memory or "None",
    #         "user_message": user_message,
    #     }
    # )
