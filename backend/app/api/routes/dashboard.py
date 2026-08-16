from collections import Counter

from fastapi import APIRouter, Depends
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.ioc import IOCSearch
from app.schemas.ioc import DashboardStats

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats", response_model=DashboardStats)
def get_stats(db: Session = Depends(get_db)):
    all_searches = db.query(IOCSearch).order_by(desc(IOCSearch.created_at)).all()

    verdict_counts = Counter(s.verdict for s in all_searches)
    type_counts = Counter(s.ioc_type for s in all_searches)

    recent = all_searches[:10]

    # score trend: last 20 searches, oldest -> newest, for a sparkline/line chart
    trend_source = list(reversed(all_searches[:20]))
    trend = [
        {"label": s.created_at.strftime("%m/%d %H:%M"), "score": s.risk_score, "value": s.value[:24]}
        for s in trend_source
    ]

    return DashboardStats(
        total_searches=len(all_searches),
        critical_count=verdict_counts.get("critical", 0),
        high_count=verdict_counts.get("high", 0),
        medium_count=verdict_counts.get("medium", 0),
        low_count=verdict_counts.get("low", 0),
        by_type=dict(type_counts),
        recent=recent,
        score_trend=trend,
    )
