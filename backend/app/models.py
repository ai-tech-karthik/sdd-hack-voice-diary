from sqlalchemy import Column, Integer, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class UserProfile(Base):
    __tablename__ = "user_profile"

    id = Column(Integer, primary_key=True, default=1)
    name = Column(Text, nullable=True)
    agent_name = Column(Text, nullable=True, default="Aria")
    pin_hash = Column(Text, nullable=True)
    pin_salt = Column(Text, nullable=True)
    conversation_duration_min = Column(Integer, default=15)
    prayer_duration_min = Column(Integer, default=5)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Session(Base):
    __tablename__ = "sessions"

    id = Column(Text, primary_key=True)
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)
    status = Column(Text, default="active")  # active | complete | failed
    transcript = Column(Text, nullable=True)  # stored as JSON string
    diary_synthesis_status = Column(Text, default="pending")
    extraction_status = Column(Text, default="pending")
    next_session_notification = Column(Text, nullable=True)

    diary_entries = relationship("DiaryEntry", back_populates="session")
    session_entities = relationship("SessionEntity", back_populates="session")
    domain_scores = relationship("DomainScore", back_populates="session")


class DiaryEntry(Base):
    __tablename__ = "diary_entries"

    id = Column(Text, primary_key=True)
    session_id = Column(Text, ForeignKey("sessions.id"))
    content = Column(Text, nullable=True)
    raw_transcript_fallback = Column(Text, nullable=True)
    is_fallback = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("Session", back_populates="diary_entries")


class Entity(Base):
    __tablename__ = "entities"

    id = Column(Text, primary_key=True)
    type = Column(Text)  # person | event | sentiment | domain
    label = Column(Text)
    first_seen_at = Column(DateTime, default=datetime.utcnow)

    person = relationship("Person", back_populates="entity", uselist=False)
    session_entities = relationship("SessionEntity", back_populates="entity")


class Person(Base):
    __tablename__ = "people"

    id = Column(Text, primary_key=True)
    entity_id = Column(Text, ForeignKey("entities.id"))
    relationship_label = Column(Text, nullable=True)

    entity = relationship("Entity", back_populates="person")


class SessionEntity(Base):
    __tablename__ = "session_entities"

    session_id = Column(Text, ForeignKey("sessions.id"), primary_key=True)
    entity_id = Column(Text, ForeignKey("entities.id"), primary_key=True)
    sentiment_score = Column(Integer, nullable=True)  # -1 | 0 | 1
    domain = Column(Text, nullable=True)  # work | family | friends | null

    session = relationship("Session", back_populates="session_entities")
    entity = relationship("Entity", back_populates="session_entities")


class DomainScore(Base):
    __tablename__ = "domain_scores"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Text, ForeignKey("sessions.id"))
    domain = Column(Text)  # work | family | friends
    score = Column(Integer)  # -1 | 0 | 1
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship("Session", back_populates="domain_scores")


class Summary(Base):
    __tablename__ = "summaries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    period_type = Column(Text)  # week | month
    period_start = Column(DateTime)
    period_end = Column(DateTime)
    content = Column(Text)
    generated_at = Column(DateTime, default=datetime.utcnow)
