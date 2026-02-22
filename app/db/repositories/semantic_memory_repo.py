from app.db.models import SemanticMemory
from sqlalchemy.orm import Session
from datetime import datetime
import uuid


def get_semantic_memory(
    db: Session,
    *,
    user_id,
) -> SemanticMemory | None:
    """
    Returns semantic memory row for a user.
    """
    return (
        db.query(SemanticMemory)
        .filter(SemanticMemory.user_id == user_id)
        .one_or_none()
    )


def get_or_create_semantic_memory(
    db: Session,
    *,
    user_id,
) -> SemanticMemory:
    """
    Safe getter for semantic memory.
    Always returns a valid row.
    """

    semantic = get_semantic_memory(db, user_id=user_id)

    if semantic:
        return semantic

    semantic = SemanticMemory(
        user_id=user_id,
        core_beliefs="[]",
        stressors="[]",
        philosophies_liked="[]",
        insights_of_user="[]",
        user_facts="[]",
    )

    db.add(semantic)
    db.commit()
    db.refresh(semantic)

    return semantic
