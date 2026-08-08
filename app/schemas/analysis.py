"""Analysis schemas."""

from pydantic import BaseModel


class DetectionItem(BaseModel):
    class_name: str
    confidence: float
    x1: float
    y1: float
    x2: float
    y2: float


class SearchRequest(BaseModel):
    query: str
    top_k: int = 10


class ChatRequest(BaseModel):
    question: str
    top_k: int = 5


class ChatResponse(BaseModel):
    answer: str
    sources: list[str]


class TimelineItem(BaseModel):
    timestamp_seconds: float
    title: str
    description: str
