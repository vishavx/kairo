from pydantic import BaseModel, Field
from typing import List
from enum import Enum


class WarmUpResponse(BaseModel):
    response_text: str = Field(
        description="Natural, warm response to the user"
    )
    light_intensity: float = Field(
        ge=0.00, le=1.00,
        description="Estimated emotional intensity (0.0 to 1.0)"
        )


class PrimaryEmotion(str, Enum):
    happy = "happy"
    sad = "sad"
    angry = "angry"
    stressed = "stressed"
    neutral = "neutral"


class SecondaryEmotion(str, Enum):
    excited = "excited"
    guilty = "guilty"
    ashamed = "ashamed"
    fearful = "fearful"
    lonely = "lonely"
    hopeless = "hopeless"
    overwhelmed = "overwhelmed"
    confused = "confused"
    shocked = "shocked"
    depressed = "depressed"
    anxious = "anxious"


class RiskLevel(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class IntentTag(str, Enum):
    dumping_weight = "dumping_weight"
    stuck_in_options = "stuck_in_options"
    whys_and_hows = "whys_and_hows"
    spark_of_will = "spark_of_will"
    needs_motivation = "needs_motivation"
    self_attack = "self_attack"


class WorkingMemoryResult(BaseModel):
    focus_shift: bool = Field(
        description="True if the user's latest topic has changed from previous working memory"
    )
    summary: str
    current_focus: str
    primary_emotion: PrimaryEmotion
    secondary_emotions: List[SecondaryEmotion] = Field(default_factory=list)
    intensity: float = Field(ge=0.00, le=1.00)
    risk_level: RiskLevel
    intent_tags: List[IntentTag] = Field(default_factory=list)
    


class SemanticPromotionResult(BaseModel):
    core_beliefs: List[str] = Field(
        default_factory=list,
        description="Deeply held values or stable beliefs the user seems to hold"
    )
    stressors: List[str] = Field(
        default_factory=list,
        description="Recurring sources of stress or triggers"
    )
    philosophies_liked: List[str] = Field(
        default_factory=list,
        description="Philosophical or value-based frameworks the user resonates with"
    )
    insights_of_user: List[str] = Field(
        default_factory=list,
        description="Stable insights about how the user thinks or reflects"
    )

class Prompt4Response(BaseModel):
    response_text: str 
    # intensity: float = Field(
    #     description="Estimated emotional intensity (0.0 to 1.0)"
    # )
    

class LightResponseResult(BaseModel):
    response_text: str
    intensity: float = Field(
        ge=0.00, le=1.00,
        description="Estimated emotional intensity (0.0 to 1.0)"
        )
