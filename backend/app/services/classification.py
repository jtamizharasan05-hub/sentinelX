"""
Regex-based IOC classification and normalization.

Supports: IPv4 addresses, domains, URLs, and MD5/SHA1/SHA256 hashes.
Deliberately conservative -- malformed or ambiguous input raises
ValueError with a clear message rather than guessing.
"""
import ipaddress
import re
from dataclasses import dataclass
from urllib.parse import urlparse

_HASH_PATTERNS = {
    "md5": re.compile(r"^[a-fA-F0-9]{32}$"),
    "sha1": re.compile(r"^[a-fA-F0-9]{40}$"),
    "sha256": re.compile(r"^[a-fA-F0-9]{64}$"),
}

# RFC-1035-ish, requires a valid TLD (2+ alpha chars) so we don't
# misclassify things like "not_a_domain" or stray words as domains.
_DOMAIN_RE = re.compile(
    r"^(?=.{1,253}$)(?!-)[A-Za-z0-9-]{1,63}(?<!-)"
    r"(\.(?!-)[A-Za-z0-9-]{1,63}(?<!-))*\.[A-Za-z]{2,63}$"
)

_URL_SCHEME_RE = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.\-]*://")


class ClassificationError(ValueError):
    pass


@dataclass
class ClassifiedIOC:
    value: str          # normalized value
    ioc_type: str        # ip | domain | url | hash
    hash_algo: str | None = None


def classify(raw: str) -> ClassifiedIOC:
    if raw is None:
        raise ClassificationError("Empty input.")

    candidate = raw.strip()
    if not candidate:
        raise ClassificationError("Empty input.")

    # Defang support: users often paste "hxxp://", "example[.]com", "1[.]2.3.4"
    candidate = _refang(candidate)

    # 1. URL (must have a scheme, or look like one with a path/query)
    if _URL_SCHEME_RE.match(candidate) or _looks_like_bare_url(candidate):
        return _classify_url(candidate)

    # 2. IPv4
    ip_result = _try_classify_ip(candidate)
    if ip_result:
        return ip_result

    # 3. Hash
    hash_result = _try_classify_hash(candidate)
    if hash_result:
        return hash_result

    # 4. Domain
    if _DOMAIN_RE.match(candidate):
        return ClassifiedIOC(value=candidate.lower(), ioc_type="domain")

    raise ClassificationError(
        f"'{raw}' does not match a known IOC format "
        f"(IPv4, domain, URL, or MD5/SHA1/SHA256 hash)."
    )


def _refang(value: str) -> str:
    value = value.replace("[.]", ".").replace("(.)", ".")
    value = re.sub(r"hxxp", "http", value, flags=re.IGNORECASE)
    value = value.replace("[:]", ":")
    return value


def _looks_like_bare_url(value: str) -> bool:
    """Catches things like 'example.com/path?x=1' with no scheme."""
    if "/" not in value:
        return False
    host = value.split("/", 1)[0]
    return bool(_DOMAIN_RE.match(host)) or bool(_try_classify_ip(host))


def _classify_url(value: str) -> ClassifiedIOC:
    normalized = value if _URL_SCHEME_RE.match(value) else f"http://{value}"
    parsed = urlparse(normalized)
    if not parsed.netloc:
        raise ClassificationError(f"'{value}' looks like a URL but has no valid host.")
    return ClassifiedIOC(value=normalized, ioc_type="url")


def _try_classify_ip(value: str) -> ClassifiedIOC | None:
    try:
        ip = ipaddress.ip_address(value)
    except ValueError:
        return None
    if ip.version != 4:
        raise ClassificationError("IPv6 is not currently supported -- only IPv4.")
    return ClassifiedIOC(value=str(ip), ioc_type="ip")


def _try_classify_hash(value: str) -> ClassifiedIOC | None:
    for algo, pattern in _HASH_PATTERNS.items():
        if pattern.match(value):
            return ClassifiedIOC(value=value.lower(), ioc_type="hash", hash_algo=algo)
    return None
