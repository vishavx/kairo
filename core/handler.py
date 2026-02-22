from datetime import datetime, timedelta
from app.logs.logging import logger
from app.response.mode_decider import decide_response_mode
from app.response.strategy_builder import build_response_strategy
from app.memory.semantic_promoter import promote_working_to_semantic
from app.prompts.run_prompt1 import run_prompt1
from app.prompts.run_prompt2 import update_working_memory
from app.prompts.run_prompt4 import run_prompt4
from app.prompts.run_prompt5 import run_prompt5
from app.db.models import WorkingMemory
from app.db.repositories.session_history_repo import (
    save_session_message,
    get_recent_session_history,
)
from app.db.repositories.working_memory_repo import (
    save_working_memory,
    get_working_memory,
)
from app.memory.serializer import (
    serialize_semantic_memory,
    serialize_working_memory,
)



def handle_user_message(
    *,
    db,
    user_id: str,
    session_id: str,
    user_message: str,
    working_memory,
    semantic_memory,
    message_count: int,
    last_intensity: float | None,
):

    now = datetime.utcnow()

    semantic_memory_text = serialize_semantic_memory(semantic_memory)
    working_memory_text = serialize_working_memory(working_memory)

    if last_intensity is None:
        last_intensity = 0.0


    # ─────────────────────────────
    # 1️⃣ WARM-UP GATE
    # ─────────────────────────────

    char_length = len(user_message.strip())

    warm_up = (
        message_count == 0
        and char_length < 15
    )

    logger.info(
        f"WARM_UP_CHECK | user={user_id} | last_intensity={last_intensity} | warm_up={warm_up}"
    )


    # ─────────────────────────────
    # 2️⃣ WARM-UP FLOW (PROMPT 1 ONLY)
    # ─────────────────────────────
    if warm_up:
        warmup_result = run_prompt1(user_message)
        last_intensity = warmup_result.light_intensity

        logger.info(
            f"PROMPT1 | intensity={last_intensity} | response_sent={last_intensity < 0.4}"
        )


        if last_intensity < 0.4:
            save_session_message(
                db,
                user_id=user_id,
                session_id=session_id,
                role="user",
                content=user_message,
            )
            save_session_message(
                db,
                user_id=user_id,
                session_id=session_id,
                role="ai",
                content=warmup_result.response_text,
            )
            return {
                "response": warmup_result.response_text,
                "last_intensity": last_intensity,
                "message_count": 0,
            }

        # Exit warm-up, continue with SAME message
        warm_up = False
        # message_count += 1



    session_history_text = get_recent_session_history(
        db,
        user_id=user_id,
        session_id=session_id,
    )
    working_memory = get_working_memory(
        db,
        user_id=user_id,
    )
    if working_memory is None:
            logger.info(
                f"WORKING_MEMORY_INIT | user={user_id} | session={session_id}"
            )
            working_memory = WorkingMemory(
                user_id=user_id,
                session_id=session_id,
                summary="",
                current_focus="",
                emotional_arc="",
                intent_tags=""
            )    

    # ─────────────────────────────
    # 3️⃣ DEEP TRIGGER
    # ─────────────────────────────

    deep_trigger = (
        (
            char_length > 250
            or message_count % 5 == 0
        )
        or last_intensity > 0.75
    )
    logger.info(
        f"DEEP_TRIGGER | message_count={message_count} | intensity={last_intensity} | deep={deep_trigger}"
    )

    # ─────────────────────────────
    # 4️⃣ DEEP PATH 
    # ─────────────────────────────
    if deep_trigger:

        # prompt2
        result = update_working_memory(
            user_message=user_message,
            working_memory=working_memory_text,
            session_history=session_history_text
        )
        if result.primary_emotion == "neutral" or result.risk_level=="low" :
            last_intensity = min(result.intensity, 0.4)
        else:
            last_intensity = result.intensity


        logger.info(
        f"EMOTION | primary={result.primary_emotion} "
        f"| secondary={result.secondary_emotions} "
        f"| intensity={result.intensity} "
        f"| risk={result.risk_level} "
        f"| intent={result.intent_tags} "
        f"| focus_shift={result.focus_shift}"
        )


        # Focus shift handling
        if result.focus_shift and working_memory!=None:
            promote_working_to_semantic(
                db=db,
                working_memory=working_memory
            )
            logger.info("FOCUS_SHIFT | promoting working memory to semantic")

        working_memory.summary = result.summary
        working_memory.current_focus = result.current_focus
        working_memory.emotional_arc = (
            result.primary_emotion,
            result.secondary_emotions
        )
        working_memory.intent_tags=result.intent_tags
        save_working_memory(
            db,
            working_memory=working_memory
        )

        response_mode = decide_response_mode(result)
        strategy = build_response_strategy(result, response_mode)

        logger.info(f"MODE_SELECTED | mode={response_mode}")
        logger.info(
            f"STRATEGY | tones={strategy['tone']} "
            f"| philosophies={strategy['philosophy_signals']} "
            f"| variation={strategy['variation_seed']} "
            f"| quote={strategy['allow_explicit_quote']}"
        )



        result2 = run_prompt4(
            strategy=strategy,
            session_history=session_history_text,
            user_message=user_message
        )
        response_text = result2.response_text



    # ─────────────────────────────
    # 5️⃣ LIGHT PATH (PROMPT 5)
    # ─────────────────────────────
    else:
        result = run_prompt5(
            intent_tags=working_memory.intent_tags,
            session_history=session_history_text,
            semantic_memory=semantic_memory_text,
            user_message=user_message
        )

        response_text = result.response_text
        last_intensity = result.intensity

    # ─────────────────────────────
    # 6️⃣ UPDATE STATE
    # ─────────────────────────────
    message_count += 1

    save_session_message(
        db,
        user_id=user_id,
        session_id=session_id,
        role="user",
        content=user_message,
    )

    save_session_message(
        db,
        user_id=user_id,
        session_id=session_id,
        role="ai",
        content=response_text,
    )


    return {
        "response": response_text,
        "last_intensity": last_intensity,
        "message_count": message_count,
    }