"""
Fault-tolerant OSINT enrichment layer.

Each source is wrapped so that a timeout, network error, missing API
key, or unexpected response shape never crashes the request -- it just
produces an EnrichmentOutcome(status="error"/"timeout"/"skipped") that
the scoring engine treats as "no signal" from that source. Sources are
queried concurrently so one slow API doesn't block the others.
"""
import concurrent.futures
import json
from dataclasses import dataclass, field
from typing import Any

import requests

from app.core.config import get_settings
from app.services.classification import ClassifiedIOC

settings = get_settings()


@dataclass
class EnrichmentOutcome:
    source: str
    status: str                    # ok | error | skipped | timeout
    summary: str = ""
    data: dict[str, Any] = field(default_factory=dict)


def _query_urlhaus(ioc: ClassifiedIOC) -> EnrichmentOutcome:
    if not settings.URLHAUS_AUTH_KEY:
        return EnrichmentOutcome(
            "urlhaus",
            "skipped",
            "No URLHAUS_AUTH_KEY configured."
        )

    try:
        headers = {
            "Auth-Key": settings.URLHAUS_AUTH_KEY
        }

        if ioc.ioc_type == "url":
            resp = requests.post(
                "https://urlhaus-api.abuse.ch/v1/url/",
                headers=headers,
                data={"url": ioc.value},
                timeout=settings.ENRICHMENT_TIMEOUT_SECONDS,
            )
        else:  # domain
            resp = requests.post(
                "https://urlhaus-api.abuse.ch/v1/host/",
                headers=headers,
                data={"host": ioc.value},
                timeout=settings.ENRICHMENT_TIMEOUT_SECONDS,
            )

    except requests.Timeout:
        return EnrichmentOutcome(
            "urlhaus",
            "timeout",
            "URLHaus did not respond in time."
        )

    except requests.RequestException as exc:
        return EnrichmentOutcome(
            "urlhaus",
            "error",
            f"URLHaus request failed: {exc}"
        )

    if resp.status_code != 200:
        return EnrichmentOutcome(
            "urlhaus",
            "error",
            f"URLHaus returned HTTP {resp.status_code}."
        )

    try:
        payload = resp.json()
    except ValueError as exc:
        return EnrichmentOutcome(
            "urlhaus",
            "error",
            f"Unexpected URLHaus response shape: {exc}"
        )

    if payload.get("query_status") != "ok":
        return EnrichmentOutcome(
            "urlhaus",
            "ok",
            "Not found in URLHaus malware URL database.",
            {"listed": False}
        )

    url_status = payload.get("url_status") or payload.get("urlhaus_reference", "")
    threat = payload.get("threat", "malware_download")

    summary = (
        f"Listed in URLHaus as an active malware "
        f"distribution point ({threat})."
    )

    return EnrichmentOutcome(
        "urlhaus",
        "ok",
        summary,
        {
            "listed": True,
            "threat": threat,
            "status": url_status
        },
    )

def enrich(ioc: ClassifiedIOC) -> list[EnrichmentOutcome]:
    """Fan out to every source relevant to this IOC type, in parallel."""
    jobs = _select_sources(ioc)

    if not jobs:
        return []

    results: list[EnrichmentOutcome] = []

    with concurrent.futures.ThreadPoolExecutor(
        max_workers=len(jobs)
    ) as pool:
        futures = {
            pool.submit(fn, ioc): name
            for name, fn in jobs
        }

        for future in concurrent.futures.as_completed(
            futures,
            timeout=settings.ENRICHMENT_TIMEOUT_SECONDS + 2
        ):
            name = futures[future]

            try:
                results.append(future.result())
            except Exception as exc:
                results.append(
                    EnrichmentOutcome(
                        source=name,
                        status="error",
                        summary=str(exc)[:200]
                    )
                )

    # Keep a stable order regardless of completion order
    order = {
        name: i
        for i, (name, _) in enumerate(jobs)
    }

    results.sort(
        key=lambda r: order.get(r.source, 99)
    )

    return results

def _select_sources(ioc: ClassifiedIOC):
    if ioc.ioc_type == "ip":
        return [("abuseipdb", _query_abuseipdb), ("ip_api", _query_ip_api), ("alienvault_otx", _query_otx)]
    if ioc.ioc_type == "domain":
        return [("alienvault_otx", _query_otx), ("urlhaus", _query_urlhaus)]
    if ioc.ioc_type == "url":
        return [("urlhaus", _query_urlhaus), ("alienvault_otx", _query_otx)]
    if ioc.ioc_type == "hash":
        return [("alienvault_otx", _query_otx)]
    return []


def _get(url: str, headers: dict | None = None, params: dict | None = None) -> requests.Response:
    return requests.get(url, headers=headers, params=params, timeout=settings.ENRICHMENT_TIMEOUT_SECONDS)


# ---------------------------------------------------------------- OTX -----
def _query_otx(ioc: ClassifiedIOC) -> EnrichmentOutcome:
    if not settings.OTX_API_KEY:
        return EnrichmentOutcome("alienvault_otx", "skipped", "No OTX_API_KEY configured.")

    section_map = {"ip": "IPv4", "domain": "domain", "url": "url", "hash": "file"}
    section = section_map[ioc.ioc_type]
    indicator = ioc.value

    if ioc.ioc_type == "url":
        # OTX expects URL indicators unencoded in the path
        endpoint = f"https://otx.alienvault.com/api/v1/indicators/url/{requests.utils.quote(indicator, safe='')}/general"
    else:
        endpoint = f"https://otx.alienvault.com/api/v1/indicators/{section}/{indicator}/general"

    try:
        resp = _get(endpoint, headers={"X-OTX-API-KEY": settings.OTX_API_KEY})
    except requests.Timeout:
        return EnrichmentOutcome("alienvault_otx", "timeout", "OTX did not respond in time.")
    except requests.RequestException as exc:
        return EnrichmentOutcome("alienvault_otx", "error", f"OTX request failed: {exc}")

    if resp.status_code == 404:
        return EnrichmentOutcome("alienvault_otx", "ok", "No pulses found.", {"pulse_count": 0})
    if resp.status_code != 200:
        return EnrichmentOutcome("alienvault_otx", "error", f"OTX returned HTTP {resp.status_code}.")

    try:
        payload = resp.json()
        pulse_count = payload.get("pulse_info", {}).get("count", 0)
        pulse_names = [p.get("name") for p in payload.get("pulse_info", {}).get("pulses", [])[:5]]
    except (ValueError, AttributeError) as exc:
        return EnrichmentOutcome("alienvault_otx", "error", f"Unexpected OTX response shape: {exc}")

    summary = f"{pulse_count} threat-intel pulse(s) reference this indicator."
    return EnrichmentOutcome("alienvault_otx", "ok", summary, {"pulse_count": pulse_count, "pulse_names": pulse_names})


# ----------------------------------------------------------- AbuseIPDB ----
def _query_abuseipdb(ioc: ClassifiedIOC) -> EnrichmentOutcome:
    if not settings.ABUSEIPDB_API_KEY:
        return EnrichmentOutcome("abuseipdb", "skipped", "No ABUSEIPDB_API_KEY configured.")

    try:
        resp = _get(
            "https://api.abuseipdb.com/api/v2/check",
            headers={"Key": settings.ABUSEIPDB_API_KEY, "Accept": "application/json"},
            params={"ipAddress": ioc.value, "maxAgeInDays": 90},
        )
    except requests.Timeout:
        return EnrichmentOutcome("abuseipdb", "timeout", "AbuseIPDB did not respond in time.")
    except requests.RequestException as exc:
        return EnrichmentOutcome("abuseipdb", "error", f"AbuseIPDB request failed: {exc}")

    if resp.status_code != 200:
        return EnrichmentOutcome("abuseipdb", "error", f"AbuseIPDB returned HTTP {resp.status_code}.")

    try:
        data = resp.json()["data"]
        confidence = data.get("abuseConfidenceScore", 0)
        total_reports = data.get("totalReports", 0)
        is_whitelisted = data.get("isWhitelisted", False)
        country = data.get("countryCode")
    except (ValueError, KeyError) as exc:
        return EnrichmentOutcome("abuseipdb", "error", f"Unexpected AbuseIPDB response shape: {exc}")

    summary = f"Abuse confidence {confidence}% across {total_reports} report(s)."
    return EnrichmentOutcome(
        "abuseipdb", "ok", summary,
        {"confidence": confidence, "total_reports": total_reports, "is_whitelisted": is_whitelisted, "country": country},
    )




# --------------------------------------------------------------- IP-API ---
def _query_ip_api(ioc: ClassifiedIOC) -> EnrichmentOutcome:
    try:
        resp = _get(
            f"http://ip-api.com/json/{ioc.value}",
            params={"fields": "status,message,country,regionName,city,isp,org,as,proxy,hosting,query"},
        )
    except requests.Timeout:
        return EnrichmentOutcome("ip_api", "timeout", "IP-API did not respond in time.")
    except requests.RequestException as exc:
        return EnrichmentOutcome("ip_api", "error", f"IP-API request failed: {exc}")

    if resp.status_code != 200:
        return EnrichmentOutcome("ip_api", "error", f"IP-API returned HTTP {resp.status_code}.")

    try:
        payload = resp.json()
    except ValueError as exc:
        return EnrichmentOutcome("ip_api", "error", f"Unexpected IP-API response shape: {exc}")

    if payload.get("status") != "success":
        return EnrichmentOutcome("ip_api", "error", payload.get("message", "IP-API lookup failed."))

    summary = f"{payload.get('city', 'Unknown city')}, {payload.get('country', 'Unknown country')} — {payload.get('isp', 'unknown ISP')}."
    return EnrichmentOutcome(
        "ip_api", "ok", summary,
        {
            "country": payload.get("country"),
            "city": payload.get("city"),
            "isp": payload.get("isp"),
            "org": payload.get("org"),
            "as": payload.get("as"),
            "is_proxy": payload.get("proxy", False),
            "is_hosting": payload.get("hosting", False),
        },
    )


def outcome_to_json(outcome: EnrichmentOutcome) -> str:
    return json.dumps(outcome.data)
