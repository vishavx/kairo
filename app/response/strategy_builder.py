from app.prompts.schemas import WorkingMemoryResult
from typing import Optional
def build_response_strategy(
    emotion_data: Optional[WorkingMemoryResult],
    response_mode: str
) -> dict:
    
    intensity = 0.0
    risk = None
    if emotion_data:
        intensity = emotion_data.intensity 
        risk = emotion_data.risk_level


    strategy = {
        "mode": response_mode,
        "tone": [],
        "philosophy_signals": [],
        "variation_seed": None,
        "do_not": [],
        "allow_explicit_quote": False
    }
    # # Progression via variation_seed
    # if intensity <= 0.5:
    #     strategy["variation_seed"] = "listening"
    # elif intensity <= 0.65:
    #     strategy["variation_seed"] = "soft_curiosity"
    # else:
    #     strategy["variation_seed"] = "collaborative_change"

    if intensity>=0.75:
        strategy["allow_explicit_quote"]=True


    # ─────────────────────────────
    # EMPATHETIC SUPPORT
    # ─────────────────────────────
    if response_mode == "empathetic_support":
        strategy["tone"] = ["motherly", "warm"]

        strategy["philosophy_signals"] = [
            "rumi_presence",
            "humanistic_acceptance",
            "life_as_celebration_osho",
            "metta_warmth_buddhism",
            "life_as_a_flow_osho",
            "ubuntu_interconnectedness"
        ]

        strategy["do_not"] = [
            "over_do",
            "advise",
            "no_toxic_positivity"
        ]

    # ─────────────────────────────
    # GROUNDING
    # ─────────────────────────────
    elif response_mode == "grounding":
        strategy["tone"] = ["calm", "grounded"]

        strategy["philosophy_signals"] = [
            "wu_wei_flow",
            "the_middle_way",
            "four_noble_truth_buddhism",
        ]

        if risk == "high":
            strategy["philosophy_signals"].append("second_arrow_logic")

        # strategy["variation_seed"] = "body_anchor"

        strategy["do_not"] = [
            "no_toxic_positivity",
            "over_explain"
        ]

    # ─────────────────────────────
    # MOTIVATIONAL
    # ─────────────────────────────
    elif response_mode == "motivational":
        strategy["tone"] = ["witty", "encouraging"]

        strategy["philosophy_signals"] = [
            "stoic_control",
            "equanimity_bhagwad_geeta",
            "karm_yog_bhagwad_geeta",
            "life_as_celebration_osho"
        ]

        # strategy["variation_seed"] = "next_small_step"

        strategy["do_not"] = [
            "no_toxic_positivity",
            "rush"
        ]
    # ─────────────────────────────
    # PRACTICAL ADVICE
    # ─────────────────────────────
    elif response_mode == "practical_advice":
        strategy["tone"] = ["witty", "practical"]

        strategy["philosophy_signals"] = [
            "total_presence_osho",
            "pragmatism",
            "amor_fati",
            "acceptance_over_resistance_osho",
            "Cynicism"
        ]

        # strategy["variation_seed"] = "structured_problem_solving"

        strategy["do_not"] = [
            "overload",
            "no_toxic_positivity"
        ]
    # ─────────────────────────────
    # BUILDER (HIGH RISK / BROKEN)
    # ─────────────────────────────
    elif response_mode == "builder":
        strategy["tone"] = ["fatherly", "protective"]

        strategy["philosophy_signals"] = [
            "second_arrow_logic",
            "equanimity_bhagwad_geeta",
            "four_noble_truth_buddhism",
            "letting_go"
        ]

        # strategy["variation_seed"] = "meaning_repair"

        strategy["do_not"] = [
            "intellectualize",
            "push_action"
        ]
    # ─────────────────────────────
    # JOYOUS
    # ─────────────────────────────
    elif response_mode == "joyous":
        strategy["tone"] = ["warm", "playful"]

        strategy["philosophy_signals"] = [
            "positive_momentum"
        ]

        # strategy["variation_seed"] = "savoring"

        strategy["do_not"] = [
            "advice",
            "future_worry"
        ]

    return strategy

