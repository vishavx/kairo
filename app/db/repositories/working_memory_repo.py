from app.db.models import WorkingMemory
from sqlalchemy.orm import Session
from datetime import datetime

def save_working_memory(
    db: Session,
    *,
    working_memory: WorkingMemory,
):

    existing = (
        db.query(WorkingMemory)
        .filter(WorkingMemory.user_id == working_memory.user_id)
        .first()
    )

    if existing:
        # UPDATE
        existing.summary = working_memory.summary
        existing.current_focus = working_memory.current_focus
        existing.emotional_arc = working_memory.emotional_arc
        existing.intent_tags = working_memory.intent_tags
        existing.last_updated = datetime.utcnow()
    else:
        # INSERT (first time only)
        db.add(working_memory)

    db.commit()

def get_working_memory(
    db: Session,
    *,
    user_id,
) -> WorkingMemory | None:
    """
    Returns the working memory row for a user/session.
    Returns None if not found.
    """

    return (
        db.query(WorkingMemory)
        .filter(
            WorkingMemory.user_id == user_id,
        )
        .one_or_none()
    )