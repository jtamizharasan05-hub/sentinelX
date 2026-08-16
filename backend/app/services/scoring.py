"""
Rule-based threat scoring engine.

Converts a list of EnrichmentOutcome objects into a single 0-100 risk
score, with every contribution recorded as a (label, points) factor so
the reasoning is fully transparent to the user (and auditable).

The engine is deliberately isolated behind `score()` so it can be
swapped for a trained ML model later without touching callers -- the
input/output contract (outcomes in, ScoreResult out) stays the same.
"""
from dataclasses import dataclass, field

from app.services.enrichment import EnrichmentOutcome

MAX_SCORE = 100
MIN_SCORE = 0


@dataclass
class ScoreFactorResult:
    label: str
    points: int
    source: str | None = None


@dataclass
class ScoreResult:
    score: int
    verdict: str
    factors: list[ScoreFactorResult] = field(default_factory=list)


def verdict_for(score: int) -> str:
    if score >= 71:
        return "critical"
    if score >= 41:
        return "high"
    if score >= 16:
        return "medium"
    return "low"


def score(outcomes: list[EnrichmentOutcome]) -> ScoreResult:
    factors: list[ScoreFactorResult] = []

    for outcome in outcomes:
        factors.extend(_score_source(outcome))

    total = sum(f.points for f in factors)
    total = max(MIN_SCORE, min(MAX_SCORE, total))

    if not factors:
        factors.append(ScoreFactorResult("No enrichment data available -- score defaults to baseline.", 0))

    return ScoreResult(score=total, verdict=verdict_for(total), factors=factors)


def _score_source(outcome: EnrichmentOutcome) -> list[ScoreFactorResult]:
    if outcome.status == "skipped":
        return [ScoreFactorResult(f"{_label(outcome.source)} skipped ({outcome.summary})", 0, outcome.source)]
    if outcome.status in ("error", "timeout"):
        return [ScoreFactorResult(f"{_label(outcome.source)} unavailable ({outcome.status})", 0, outcome.source)]

    if outcome.source == "abuseipdb":
        return _score_abuseipdb(outcome)
    if outcome.source == "alienvault_otx":
        return _score_otx(outcome)
    if outcome.source == "urlhaus":
        return _score_urlhaus(outcome)
    if outcome.source == "ip_api":
        return _score_ip_api(outcome)
    return []


def _label(source: str) -> str:
    return {
        "abuseipdb": "AbuseIPDB",
        "alienvault_otx": "AlienVault OTX",
        "urlhaus": "URLHaus",
        "ip_api": "IP-API",
    }.get(source, source)


def _score_abuseipdb(outcome: EnrichmentOutcome) -> list[ScoreFactorResult]:
    factors = []
    confidence = outcome.data.get("confidence", 0)
    reports = outcome.data.get("total_reports", 0)

    if confidence >= 90:
        pts = 45
    elif confidence >= 70:
        pts = 35
    elif confidence >= 40:
        pts = 20
    elif confidence >= 10:
        pts = 8
    else:
        pts = 0

    if pts:
        factors.append(ScoreFactorResult(f"AbuseIPDB confidence score {confidence}%", pts, "abuseipdb"))

    if reports >= 50 and pts:
        factors.append(ScoreFactorResult(f"High report volume on AbuseIPDB ({reports} reports)", 8, "abuseipdb"))

    if outcome.data.get("is_whitelisted"):
        factors.append(ScoreFactorResult("IP is whitelisted on AbuseIPDB", -15, "abuseipdb"))

    return factors


def _score_otx(outcome: EnrichmentOutcome) -> list[ScoreFactorResult]:
    pulse_count = outcome.data.get("pulse_count", 0)
    if pulse_count == 0:
        return [ScoreFactorResult("No AlienVault OTX threat pulses reference this indicator", 0, "alienvault_otx")]

    if pulse_count >= 20:
        pts = 40
    elif pulse_count >= 5:
        pts = 25
    elif pulse_count >= 1:
        pts = 12
    else:
        pts = 0

    return [ScoreFactorResult(f"Referenced in {pulse_count} AlienVault OTX threat pulse(s)", pts, "alienvault_otx")]


def _score_urlhaus(outcome: EnrichmentOutcome) -> list[ScoreFactorResult]:
    if not outcome.data.get("listed"):
        return [ScoreFactorResult("Not listed in URLHaus malware database", 0, "urlhaus")]

    threat = outcome.data.get("threat", "malware_download")
    status = outcome.data.get("status", "")
    pts = 45 if status == "online" else 30
    return [ScoreFactorResult(f"Listed in URLHaus for {threat} (status: {status or 'unknown'})", pts, "urlhaus")]


def _score_ip_api(outcome: EnrichmentOutcome) -> list[ScoreFactorResult]:
    factors = []
    if outcome.data.get("is_proxy"):
        factors.append(ScoreFactorResult("IP-API flags this IP as a known proxy/VPN", 12, "ip_api"))
    if outcome.data.get("is_hosting"):
        factors.append(ScoreFactorResult("IP belongs to a hosting/datacenter range (common for attack infra)", 6, "ip_api"))
    return factors
