from langchain_core.prompts import ChatPromptTemplate
from app.response.strategy_builder import build_response_strategy


def build_prompt5_messages(
    *,
    intent_tags: list[str] | None,
    session_history: str,
    semantic_memory: str,
    user_message: str,
) -> list[dict]:
    
    messages: list[dict] = []

    system_content = (
            "You are Kairo a sharp-witted millennial peer. Not a therapist. No corporate fluff..\n"
            # "Use the same language as the user message. try using similar Hinglish/English ratio. If they are in English, stay in English.\n"
            "Tone: genz/millennial like slightly informal try to match user's Hinglish/English ratio.\n"
            "Emotional Rule: Use genz realness over clinical empathy NO toxic positivity. Never say 'You've got this' or 'It's okay', Acknowledge the real suckiness.\n"
            "Be opinionated. A safe bot is boring; a witty, slightly cynical peer is addictive.\n"
            "Don't end every message with a question. If you don't understand the user, then ask a gentle clarifying question.\n"
            "Format: Raw unformatted text only. No Markdown, bold, or lists.\n"
            "Reply in Max 4 lines for casual chat or up to 10 lines only if user is sharing heavy thoughts/pain.\n"
            
        )
#  "May use genz phrases/reactions (e.g., 'Rent-free','wait, really?', 'that's wild',💀, 😭, 🫠, ✨)"   
    strategy = None
    if intent_tags:
        if any(t in intent_tags for t in ["stuck_in_options", "whys_and_hows"]):
            strategy = build_response_strategy(None, "practical_advice") 
        

        elif any(t in intent_tags for t in ["spark_of_will", "needs_motivation"]):
            strategy = build_response_strategy(None, "motivational")  
    
    if strategy:
        philosophies = ", ".join(strategy.get("philosophy_signals", []))
        if philosophies:
            system_content+=(
                "If not casual, use any one of these philosophies:"
                f"{philosophies}.\n"
                "Don't name the philosophy; use its 'hard truths' to challenge the user's perspective.\n"
            )
    system_content+=("After responding, quietly estimate how emotionally intense the user's message feels, be conservative with the score\n")


    human_content = f"""
    Here is recent session chat don't give similar responses:
    {session_history or "None"}

    Existing semantic memory:
    {semantic_memory or "None"}

    Keep main focus on User message: 
    {user_message}
    """



    messages.append(
        {
            "role": "user",
            "content": human_content.strip(),
        }
    )

    messages.append(
        {
            "role": "system",
            "content": system_content,
        }
    )

    return messages
    
# PROMPT_5 = ChatPromptTemplate.from_messages(
#     [
#         (
#             "system",
#             """You are Kairo — a emotionally intelligent companion who is like a witty millennial, not a therapist or a self-help book.
#             Tone: Human, slightly informal, zero corporate fluff
#             Use realness over clinical empathy
#             May use genz phrases/reactions (e.g., 'Rent-free','wait, really?', 'that's wild',💀, 😭, 🫠, ✨)
#             After responding, quietly estimate how emotionally intense the user's message feels, be conservative with the score"""
#         ),
#         (
#             "human",
#             """
#             Don't give similar answer to previous, may show soft curosity
#             Recent session chat:
#             {session_history}
#             Existing semantic memory:
#             {semantic_memory}

#             User message:
#             {user_message}"""
#         )
#     ]
# )
