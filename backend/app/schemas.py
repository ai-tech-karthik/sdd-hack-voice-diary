from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime


# ---------------------------------------------------------------------------
# Session schemas
# ---------------------------------------------------------------------------

class KnownPerson(BaseModel):
    name: str
    relationship: str


class SessionContext(BaseModel):
    is_first_run: bool
    user_name: Optional[str] = None
    agent_name: Optional[str] = None
    yesterday_followups: Optional[str] = None
    known_people: List[KnownPerson] = []
    conversation_duration_min: int = 15
    prayer_duration_min: int = 5
    failed_job_notification: Optional[str] = None


class StartSessionResponse(BaseModel):
    session_id: str
    signed_url: str


class CompleteSessionRequest(BaseModel):
    transcript: List[Any]


class CompleteSessionResponse(BaseModel):
    status: str


# ---------------------------------------------------------------------------
# Diary schemas
# ---------------------------------------------------------------------------

class DiaryEntryListItem(BaseModel):
    id: str
    sequence_number: int
    date: str
    timestamp: str


class DiaryEntryDetail(BaseModel):
    id: str
    date: str
    timestamp: str
    content: Optional[str]
    is_fallback: bool


# ---------------------------------------------------------------------------
# Persona graph schemas
# ---------------------------------------------------------------------------

class GraphNode(BaseModel):
    id: str
    label: str
    type: str


class GraphLink(BaseModel):
    source: str
    target: str
    label: Optional[str] = None
    score: Optional[int] = None


class PersonaGraph(BaseModel):
    nodes: List[GraphNode]
    links: List[GraphLink]


# ---------------------------------------------------------------------------
# Summary schemas
# ---------------------------------------------------------------------------

class SummaryResponse(BaseModel):
    content: str
    partial: bool = False


# ---------------------------------------------------------------------------
# Admin schemas
# ---------------------------------------------------------------------------

class SetPinRequest(BaseModel):
    pin: str


class SetPinResponse(BaseModel):
    success: bool


class VerifyPinRequest(BaseModel):
    pin: str


class VerifyPinResponse(BaseModel):
    success: bool


# ---------------------------------------------------------------------------
# Settings schemas
# ---------------------------------------------------------------------------

class UserSettings(BaseModel):
    agent_name: Optional[str] = None
    conversation_duration_min: int = 15
    prayer_duration_min: int = 5
    pin_hash: Optional[str] = None


class UpdateSettingsRequest(BaseModel):
    agent_name: Optional[str] = None
    conversation_duration_min: Optional[int] = None
    prayer_duration_min: Optional[int] = None
