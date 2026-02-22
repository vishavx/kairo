from datetime import datetime
import json
from sqlalchemy.orm import Session
from app.db.models import SemanticMemory
from app.db.models import WorkingMemory
from app.prompts.prompt3 import PROMPT_3
from app.prompts.schemas import SemanticPromotionResult
from app.llm.openai_client import get_chat_model
from app.memory.serializer import (
    serialize_semantic_memory,
    serialize_working_memory,
)

def promote_working_to_semantic(
    *,
    db: Session,
    working_memory:WorkingMemory,
) -> None:
    """
    Promote working memory into semantic memory.
    Safe against duplicates.
    """

    if not working_memory:
        return
    
    #  ALWAYS query first
    semantic_memory = (
        db.query(SemanticMemory)
        .filter(SemanticMemory.user_id == working_memory.user_id)
        .one_or_none()
    )

    # 🆕 Create only if truly missing
    if semantic_memory is None:
        semantic_memory = SemanticMemory(
            user_id=working_memory.user_id,
            core_beliefs="[]",
            philosophies_liked="[]",
            stressors="[]",
            insights_of_user="[]",
            user_facts=None,
        )
        db.add(semantic_memory)
        db.flush()
        # db.commit()
        # db.refresh(semantic_memory)

    semantic_memory_text = serialize_semantic_memory(semantic_memory)
    working_memory_text = serialize_working_memory(working_memory)

    #  LLM promotion
    model = get_chat_model()
    chain = PROMPT_3 | model.with_structured_output(SemanticPromotionResult)

    result:SemanticPromotionResult = chain.invoke(
        {
            "working_memory": working_memory_text,
            "semantic_memory": semantic_memory_text or "None",
        }
    )
    if not any([
        result.core_beliefs,
        result.stressors,
        result.philosophies_liked,
        result.insights_of_user,
    ]):
        return

    #  Merge, don’t overwrite
    # def merge(old, new):
    #     return json.dumps(list(set(json.loads(old) + new)))

    def safe_merge(old_json: str | None, new_list: list[str] | None) -> str:
        try:
            old_list = json.loads(old_json) if old_json else []
        except Exception:
            old_list = []

        new_list = new_list or []
        merged = list(set(old_list + new_list))
        return json.dumps(merged, ensure_ascii=False)

    semantic_memory.core_beliefs = safe_merge(
        semantic_memory.core_beliefs, result.core_beliefs
    )
    semantic_memory.stressors = safe_merge(
        semantic_memory.stressors, result.stressors
    )
    semantic_memory.philosophies_liked = safe_merge(
        semantic_memory.philosophies_liked, result.philosophies_liked
    )
    semantic_memory.insights_of_user = safe_merge(
        semantic_memory.insights_of_user, result.insights_of_user
    )

    semantic_memory.last_updated = datetime.utcnow()
    db.commit()


    # Persist updated semantic memory
    # semantic_memory.core_beliefs = json.dumps(result.core_beliefs)
    # semantic_memory.philosophies_liked = json.dumps(result.philosophies_liked)
    # semantic_memory.stressors = json.dumps(result.stressors)
    # semantic_memory.insights_of_user = json.dumps(result.insights_of_user)
    # semantic_memory.user_facts = json.dumps(result.user_facts)

    # semantic_memory.last_updated = datetime.utcnow()

    # db.add(semantic_memory)
    # db.commit()

