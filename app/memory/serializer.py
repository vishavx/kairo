import json
from app.db.models import WorkingMemory
from app.db.models import SemanticMemory

def serialize_semantic_memory(semantic_memory:SemanticMemory) -> str | None:
    """
    Convert SemanticMemory ORM object into compact JSON string.
    Include only non-empty fields to save tokens.
    """

    if semantic_memory is None:
        return None
    data = {}

    if semantic_memory.core_beliefs:
        data["core_beliefs"] = semantic_memory.core_beliefs

    if semantic_memory.philosophies_liked:
        data["philosophies_liked"] = semantic_memory.philosophies_liked

    if semantic_memory.stressors:
        data["stressors"] = semantic_memory.stressors

    if semantic_memory.insights_of_user:
        data["insights"] = semantic_memory.insights_of_user

    if semantic_memory.user_facts:
        data["user_facts"] = semantic_memory.user_facts

    if not data:
        return None

    return json.dumps(data, ensure_ascii=False)


def serialize_working_memory(working_memory:WorkingMemory) -> str | None:
    """
    Convert WorkingMemory ORM object into compact JSON string.
    Include only meaningful fields.
    """

    if not working_memory:
        return None

    data = {}

    if working_memory.summary:
        data["summary"] = working_memory.summary

    if working_memory.current_focus:
        data["current_focus"] = working_memory.current_focus

    if working_memory.emotional_arc:
        data["emotional_arc"] = working_memory.emotional_arc

    if working_memory.intent_tags:
        data["intent_tags"] = working_memory.intent_tags

    if not data:
        return None

    return json.dumps(data, ensure_ascii=False)
