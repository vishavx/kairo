from sqlalchemy.orm import Session
from sqlalchemy import asc
from app.db.models import SessionHistory
from app.db.models import ConversationState

# MAX_USER_MESSAGES = 3
# MAX_AI_MESSAGES = 3


# def save_session_message(
#     db: Session,
#     *,
#     user_id,
#     session_id,
#     role: str,  # "user" | "ai"
#     content: str,
# ):
#     """
#     Saves a raw session message and enforces
#     a rolling window of 3 user + 3 ai messages.
#     """

#     db.add(
#         SessionHistory(
#             user_id=user_id,
#             session_id=session_id,
#             role=role,
#             content=content,
#         )
#     )
#     db.commit()

#     prune_old_session_messages(
#         db,
#         user_id=user_id,
#         session_id=session_id,
#     )


# def prune_old_session_messages(
#     db: Session,
#     *,
#     user_id,
#     session_id,
# ):
#     """
#     Keeps at most:
#     - 3 latest user messages
#     - 3 latest ai messages
#     per session
#     """

#     # ───────── USER MESSAGES ─────────
#     user_rows = (
#         db.query(SessionHistory)
#         .filter(
#             SessionHistory.user_id == user_id,
#             SessionHistory.session_id == session_id,
#             SessionHistory.role == "user",
#         )
#         .order_by(desc(SessionHistory.created_at))
#         .all()
#     )

#     if len(user_rows) > MAX_USER_MESSAGES:
#         for row in user_rows[MAX_USER_MESSAGES:]:
#             db.delete(row)

#     # ───────── AI MESSAGES ─────────
#     ai_rows = (
#         db.query(SessionHistory)
#         .filter(
#             SessionHistory.user_id == user_id,
#             SessionHistory.session_id == session_id,
#             SessionHistory.role == "ai",
#         )
#         .order_by(desc(SessionHistory.created_at))
#         .all()
#     )

#     if len(ai_rows) > MAX_AI_MESSAGES:
#         for row in ai_rows[MAX_AI_MESSAGES:]:
#             db.delete(row)

#     db.commit()



MAX_TOTAL_MESSAGES = 6


def prune_old_session_messages(
    db: Session,
    *,
    user_id,
    session_id,
):
    """
    Keep only the latest 6 messages (3 user + 3 ai),
    ordered chronologically, starting from a user message.
    """

    rows = (
        db.query(SessionHistory)
        .filter(
            SessionHistory.user_id == user_id,
            SessionHistory.session_id == session_id,
        )
        .order_by(asc(SessionHistory.created_at))
        .all()
    )

    if len(rows) <= MAX_TOTAL_MESSAGES:
        return

    # Keep only last 6
    recent = rows[-MAX_TOTAL_MESSAGES:]

    # Ensure first message is user
    if recent and recent[0].role != "user":
        # drop the first one if it's AI
        recent = recent[1:]

    # If still more than 6 after adjustment
    if len(recent) > MAX_TOTAL_MESSAGES:
        recent = recent[-MAX_TOTAL_MESSAGES:]

    # Determine IDs to keep
    keep_ids = {row.id for row in recent}

    # Delete all others
    for row in rows:
        if row.id not in keep_ids:
            db.delete(row)

    db.commit()


def save_session_message(
    db: Session,
    *,
    user_id,
    session_id,
    role: str,
    content: str,
):

    db.add(
        SessionHistory(
            user_id=user_id,
            session_id=session_id,
            role=role,
            content=content,
        )
    )

    db.flush()  # do not commit yet

    prune_old_session_messages(
        db,
        user_id=user_id,
        session_id=session_id,
    )



def get_recent_session_history(
    db: Session,
    *,
    user_id,
    session_id: str,
) -> str:
    """
    Returns interleaved recent session history
    (max 6 messages: 3 user + 3 ai) in chronological order.
    Used for Prompt-2 / working memory updates.
    """

    rows = (
        db.query(SessionHistory)
        .filter(
            SessionHistory.user_id == user_id,
            SessionHistory.session_id == session_id,
        )
        .order_by(SessionHistory.created_at.asc())
        .all()
    )

    return "\n".join(
        f"{row.role}: {row.content}"
        for row in rows
    )



def get_or_create_state(db: Session, user_id) -> ConversationState:
    state: ConversationState | None = (
        db.query(ConversationState)
        .filter_by(user_id=user_id)
        .first()
    )

    if state:
        return state

    state = ConversationState(user_id=user_id)
    db.add(state)
    db.commit()
    db.refresh(state)
    return state