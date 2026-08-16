from datetime import datetime

from pydantic import BaseModel, ConfigDict


class IOCLookupRequest(BaseModel):
    value: str


class ScoreFactorOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    label: str
    points: int
    source: str | None = None


class EnrichmentResultOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    source: str
    status: str
    summary: str | None = None
    raw_json: str | None = None


class IOCSearchOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    value: str
    ioc_type: str
    risk_score: int
    verdict: str
    created_at: datetime
    sources: list[EnrichmentResultOut] = []
    score_factors: list[ScoreFactorOut] = []


class IOCHistoryItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    value: str
    ioc_type: str
    risk_score: int
    verdict: str
    created_at: datetime


class DashboardStats(BaseModel):
    total_searches: int
    critical_count: int
    high_count: int
    medium_count: int
    low_count: int
    by_type: dict[str, int]
    recent: list[IOCHistoryItem]
    score_trend: list[dict]
