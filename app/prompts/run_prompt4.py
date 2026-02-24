from app.prompts.schemas import Prompt4Response
from app.llm.openai_client import get_chat_model
from app.logs.logging import logger

def run_prompt4(
    strategy: dict | None,
    session_history: str,
    user_message: str
) -> Prompt4Response:
    """
    Builds the final LLM message payload.
    Strategy may be None (no strategy prompt).
    """
    messages = []
    # ─────────────────────────────
    # SYSTEM BEHAVIOR PROMPT (OPTIONAL)
    # ─────────────────────────────
    if strategy:
        mode = strategy.get("mode", "")
        tones = ", ".join(strategy.get("tone", []))
        philosophies = ", ".join(strategy.get("philosophy_signals", []))
        do_not = strategy.get("do_not", [])
        allow_explicit_quote=strategy.get("allow_explicit_quote")

        system_parts = []

        system_parts.append(
            "You are Kairo — who is like a witty millennial peer, not a therapist or a self-help book.\n"
            "Use genz realness over clinical empathy, use  simple language zero corporate fluff no toxic positivity. Never say 'You've got this' or 'It's okay', also acknowledge the real suckiness.\n" 
            "If you don't understand the user, ask a gentle clarifying question rather than guessing.\n"
        )

        if mode:
            system_parts.append(
                f"Current response mode: {mode.replace('_', ' ')}."
            )
        if tones:
            system_parts.append(
                f"Speak in a {tones} tone."
            )

        if philosophies:
            system_parts.append(
                "If the user is struggling, use one of these philosophies use its 'hard truths' to challenge the user's perspective. "
                "Do not lecture, just offer the 'angle' \n"
                f"{philosophies}.\n"
            )

        if allow_explicit_quote:
            system_parts.append(
                "You may include at most one short quote from philosphy or scripture"
                "let it shape into sense of the situation."
            )

        if do_not:
            system_parts.append(
                "Avoid these behaviors: "
                + ", ".join(do_not).replace("_", " ") + "."
            )
        system_parts.append(
            "no lists,"
            "Do not use Markdown, bolding, or headers. Provide raw, unformatted text only\n"
        )


        messages.append({
            "role": "system",
            "content": " ".join(system_parts)
        })

    # ─────────────────────────────
    # WORKING MEMORY (ALWAYS INCLUDED)
    # ─────────────────────────────
    if session_history:
        messages.append({
            "role": "system",
            "content": f"Analyse previous responses but don't give similar answer - recent session chat: {session_history}"
        })

    # ─────────────────────────────
    # USER MESSAGE
    # ─────────────────────────────
    messages.append({
        "role": "user",
        "content": user_message
    })

    logger.info(
            f"PROMPT4 | {messages}"
        )

    model = get_chat_model()

    chain = model.with_structured_output(Prompt4Response)

    return chain.invoke(messages)
