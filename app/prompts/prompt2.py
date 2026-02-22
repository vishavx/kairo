from langchain_core.prompts import ChatPromptTemplate

PROMPT_2 = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You analyze emotional state AND construct working memory, for a mental wellness AI companion."
        ),
        (
            "human",
            """User latest message:
{user_message}

Previous working memory:
{working_memory}

Recent conversation:
{session_history}

Tasks:
- Decide if the user has changed topic from previous working memory in the latest message.
- If topic change- Capture the user's current concern or topic and change working memory
- If same topic- Add changes to working memory if required
- Summarize capturing all emotional/sensitive details
- current_focus: 2-5 word label of the concern
- Identify primary emotion
- Identify valid secondary emotions if certain
- Estimate how emotionally intense the user's message feels mostly normal conversation should fall between 0.1 and 0.4 do not assign high intensity unless the user expresses strong feelings.
- Assess risk level
- Identify intent tags if clearly present


Be conservative: if uncertain, choose neutral + low risk, do not advice or assume things

"""
        )
    ]
)
