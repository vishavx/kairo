from app.prompts.prompt2 import PROMPT_2
from app.prompts.schemas import WorkingMemoryResult
from app.llm.openai_client import call_llm


def update_working_memory(
    *,
    user_message: str,
    working_memory: str,
    session_history: str
) -> WorkingMemoryResult:
    model = call_llm()

    chain = PROMPT_2 | model.with_structured_output(WorkingMemoryResult)

    return chain.invoke(
        {
            "user_message":user_message,
            "working_memory": working_memory or "",
            "session_history": session_history,
        }
    )
