import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.ioc import EnrichmentResult, IOCSearch, ScoreFactor
from app.schemas.ioc import IOCHistoryItem, IOCLookupRequest, IOCSearchOut
from app.services.classification import ClassificationError, classify
from app.services.enrichment import enrich, outcome_to_json
from app.services.scoring import score

router = APIRouter(prefix="/api/iocs", tags=["iocs"])


@router.post("/lookup", response_model=IOCSearchOut)
def lookup_ioc(payload: IOCLookupRequest, db: Session = Depends(get_db)):
    try:
        classified = classify(payload.value)
    except ClassificationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    outcomes = enrich(classified)
    result = score(outcomes)

    search = IOCSearch(
        value=classified.value,
        ioc_type=classified.ioc_type,
        risk_score=result.score,
        verdict=result.verdict,
    )
    db.add(search)
    db.flush()  # get search.id before adding children

    for outcome in outcomes:
        db.add(EnrichmentResult(
            search_id=search.id,
            source=outcome.source,
            status=outcome.status,
            summary=outcome.summary,
            raw_json=outcome_to_json(outcome),
        ))

    for factor in result.factors:
        db.add(ScoreFactor(
            search_id=search.id,
            label=factor.label,
            points=factor.points,
            source=factor.source,
        ))

    db.commit()
    db.refresh(search)
    return search


@router.get("/history", response_model=list[IOCHistoryItem])
def get_history(limit: int = 25, db: Session = Depends(get_db)):
    rows = db.query(IOCSearch).order_by(desc(IOCSearch.created_at)).limit(limit).all()
    return rows


@router.get("/{search_id}", response_model=IOCSearchOut)
def get_search(search_id: str, db: Session = Depends(get_db)):
    search = db.query(IOCSearch).filter(IOCSearch.id == search_id).first()
    if not search:
        raise HTTPException(status_code=404, detail="Search not found.")
    return search
