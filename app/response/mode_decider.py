from app.prompts.schemas import WorkingMemoryResult
def decide_response_mode(emotion_data:WorkingMemoryResult) -> str | None:
    primary = emotion_data.primary_emotion
    secondary = emotion_data.secondary_emotions or []
    intensity = emotion_data.intensity if emotion_data.intensity is not None else 0.0
    risk = emotion_data.risk_level
    intent_tags = emotion_data.intent_tags or []

    if intensity < 0.4:
        return None

    # ───────── INTENT-BASED OVERRIDES ─────────
    if "self_attack" in intent_tags:
        return "builder"

    if "dumping_weight" in intent_tags:
        return "empathetic_support"

    # if any(t in intent_tags for t in ["stuck_in_options", "whys_and_hows"]):
    #     return "practical_advice"

    # if any(t in intent_tags for t in ["spark_of_will", "needs_motivation"]):
    #     return "motivational"

    # ───────── EMOTION-BASED FALLBACK ─────────
    if primary == "happy":
        return "joyous"

    if primary in ["sad", "stressed"]:
        if any(s in secondary for s in ["ashamed", "guilty", "anxious"]):
            return "empathetic_support"
        if any(s in secondary for s in ["overwhelmed", "fearful"]):
            return "grounding"
        if any(s in secondary for s in ["lonely", "hopeless", "confused"]):
            return "motivational"

    # ───────── HIGH INTENSITY NON-HAPPY STATES ─────────
    if primary not in ["happy", "neutral"] and intensity > 0.75 or risk == "high":
        return "builder"

    # ───────── SAFE DEFAULT ─────────
    return "practical_advice"
