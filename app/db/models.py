from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Integer, Float, Boolean

from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base
import uuid
from datetime import datetime

Base = declarative_base()


# ─────────────────────────────
# USERS
# ─────────────────────────────
class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    external_id = Column(String, unique=True, index=True)  # phone number
    created_at = Column(DateTime, default=datetime.utcnow)


# ─────────────────────────────
# SESSION HISTORY (RAW)
# ─────────────────────────────
class SessionHistory(Base):
    __tablename__ = "session_history"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), index=True)
    session_id = Column(String, index=True)

    role = Column(String)  # "user" | "ai"
    content = Column(Text)

    created_at = Column(DateTime, default=datetime.utcnow)


# ─────────────────────────────
# WORKING MEMORY (ACTIVE CONTEXT)
# ─────────────────────────────
class WorkingMemory(Base):
    __tablename__ = "working_memory"

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)
    session_id = Column(String)

    summary = Column(Text)
    current_focus = Column(String)
    emotional_arc = Column(String)
    intent_tags = Column(Text)

    last_updated = Column(DateTime, default=datetime.utcnow)


# ─────────────────────────────
# SEMANTIC MEMORY (USER MODEL)
# ─────────────────────────────
class SemanticMemory(Base):
    __tablename__ = "semantic_memory"

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)

    core_beliefs = Column(Text)          # JSON string
    philosophies_liked = Column(Text)    # JSON string
    stressors = Column(Text)             # JSON string
    insights_of_user = Column(Text)      # JSON string
    user_facts = Column(Text)            # JSON string 

    last_updated = Column(DateTime, default=datetime.utcnow)


# ─────────────────────────────
# COVERSATIONAL STATE
# ─────────────────────────────
class ConversationState(Base):
    __tablename__ = "conversation_state"

    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), primary_key=True)

    session_number = Column(Integer, default=1)
    message_count = Column(Integer, default=0)
    total_messages = Column(Integer, default=0)

    last_intensity = Column(Float, default=0.0)
    last_message_time = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow)
    is_paid = Column(Boolean, default=False)
    paywall_sent = Column(Boolean, default=False)