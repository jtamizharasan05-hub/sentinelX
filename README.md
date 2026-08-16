# SentinelX — AI-Powered Threat Intelligence Platform

SentinelX is a full-stack threat intelligence platform that takes a raw
indicator of compromise (IP, domain, URL, or file hash), automatically
classifies it, enriches it against live OSINT sources, and produces a
transparent, explainable 0–100 risk score with a downloadable PDF report.

![Tech](https://img.shields.io/badge/backend-FastAPI-2dd98a) ![Tech](https://img.shields.io/badge/frontend-React%20%2B%20Tailwind-2dd98a) ![Tech](https://img.shields.io/badge/db-SQLite-2dd98a)

## Features

- **Automatic IOC classification** — regex-based detection and
  normalization for IPv4 addresses, domains, URLs, and MD5/SHA1/SHA256
  hashes, including defanged input (`hxxp://`, `1[.]2.3.4`).
- **Multi-source OSINT enrichment** — AlienVault OTX, AbuseIPDB, URLHaus,
  and IP-API, queried concurrently through a fault-tolerant integration
  layer: a missing key, timeout, or malformed response from one source
  never breaks the request or the other sources.
- **Explainable risk scoring** — a transparent rule-based engine
  converts enrichment results into a 0–100 score, with every point
  recorded as a labeled factor. The scoring engine is isolated behind a
  stable interface so it can be swapped for a trained ML model later
  without touching any caller.
- **SOC-style dashboard** — live stats, a score-trend chart, an
  indicator-type breakdown, and a recent-investigations feed.
- **PDF investigation reports** — one-click ReportLab-generated report
  per search, summarizing the verdict, score breakdown, and per-source
  findings.

## Architecture

```
sentinelx/
├── backend/                 FastAPI application
│   └── app/
│       ├── api/routes/      HTTP layer only — no business logic
│       ├── services/        classification, enrichment, scoring, PDF report
│       ├── models/          SQLAlchemy ORM models
│       ├── schemas/         Pydantic request/response contracts
│       ├── db/               engine + session
│       └── core/            settings
└── frontend/                React + Vite + Tailwind SPA
    └── src/
        ├── components/       RiskGauge, SourceResults, ScoreBreakdown, charts...
        ├── pages/            Dashboard, Investigate
        └── api/              typed API client
```

The backend follows a **layered architecture**: routes handle HTTP
concerns only, services own business logic, and the database layer is
isolated behind SQLAlchemy sessions — so any layer can be tested or
swapped independently.

## Getting started

### Backend

```bash
cd backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # optionally add OTX_API_KEY / ABUSEIPDB_API_KEY
uvicorn app.main:app --reload
```

The API is now running at `http://localhost:8000` (interactive docs at
`/docs`). SentinelX works with **zero API keys** — sources that aren't
configured are cleanly marked `skipped` rather than breaking the
lookup — but AlienVault OTX and AbuseIPDB both offer free-tier keys
that unlock significantly stronger signal.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173`. The dev server proxies `/api/*` to the
backend on port 8000.

## Design notes

- **Scoring is deliberately transparent.** Every point added or
  subtracted from a score is stored as a `ScoreFactor` row with a
  human-readable label, so an analyst (or an interviewer) can see
  exactly why an indicator was flagged.
- **The enrichment layer is fault-tolerant by construction.** Each
  OSINT integration is wrapped individually; sources run concurrently
  via a thread pool with a bounded timeout, and any exception is
  captured as an `EnrichmentOutcome(status="error"/"timeout")` instead
  of propagating. A partial-source outage degrades scoring quality —
  it never produces a 500.
- **IOC normalization handles real analyst input**, including defanged
  indicators pasted from threat reports, so the classifier doesn't
  choke on `hxxp://` or `1[.]2.3.4` the way a naive regex would.

## Tech stack

Python (FastAPI, SQLAlchemy, Pydantic, ReportLab) · React · Tailwind CSS
· Recharts · SQLite
