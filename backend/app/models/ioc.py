import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.db.database import Base


def gen_uuid() -> str:
    return str(uuid.uuid4())


class IOCSearch(Base):
    """
    One record per IOC lookup performed by a user.
    Stores the classification, aggregated score, and raw enrichment
    payload so history can be replayed without re-querying OSINT sources.
    """

    __tablename__ = "ioc_searches"

    id = Column(String, primary_key=True, default=gen_uuid)
    value = Column(String, index=True, nullable=False)          # the raw IOC as submitted
    ioc_type = Column(String, nullable=False)                    # ip | domain | url | hash
    risk_score = Column(Integer, nullable=False, default=0)      # 0-100
    verdict = Column(String, nullable=False, default="unknown")  # low | medium | high | critical | unknown
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    sources = relationship(
        "EnrichmentResult",
        back_populates="search",
        cascade="all, delete-orphan",
    )
    score_factors = relationship(
        "ScoreFactor",
        back_populates="search",
        cascade="all, delete-orphan",
    )


class EnrichmentResult(Base):
    """Raw (or normalized) response from a single OSINT source for one search."""

    __tablename__ = "enrichment_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    search_id = Column(String, ForeignKey("ioc_searches.id"), nullable=False)
    source = Column(String, nullable=False)      # alienvault_otx | abuseipdb | urlhaus | ip_api
    status = Column(String, nullable=False)      # ok | error | skipped | timeout
    summary = Column(Text, nullable=True)         # short human-readable summary
    raw_json = Column(Text, nullable=True)        # full normalized payload, json-encoded
    fetched_at = Column(DateTime, default=datetime.utcnow)

    search = relationship("IOCSearch", back_populates="sources")


class ScoreFactor(Base):
    """One explainable contribution to the final risk score."""

    __tablename__ = "score_factors"

    id = Column(Integer, primary_key=True, autoincrement=True)
    search_id = Column(String, ForeignKey("ioc_searches.id"), nullable=False)
    label = Column(String, nullable=False)        # e.g. "AbuseIPDB confidence 92%"
    points = Column(Integer, nullable=False)       # signed contribution to score
    source = Column(String, nullable=True)

    search = relationship("IOCSearch", back_populates="score_factors")
