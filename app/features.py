import math
import re
from urllib.parse import urlparse

FEATURE_NAMES = [
    "length",
    "https",
    "has_at",
    "ip_address",
    "subdomain_count",
    "domain_length",
    "tld_suspicious",
    "url_count",
    "keyword_count",
    "digit_count",
    "hyphen_count",
    "entropy",
    "has_login_keyword",
    "has_secure_keyword",
    "excessive_punctuation",
    "email_header_like",
    "body_html_script",
]

SUSPICIOUS_TLDS = {
    "xyz", "top", "tk", "ml", "ga", "cf", "gq", "work", "icu", "cam",
    "sbs", "cfd", "lol", "rest", "racing", "review", "science", "win",
    "date", "faith", "party", "trade", "webcam", "stream", "download",
    "bid", "men", "cricket", "zip", "mov",
}

KEYWORDS = [
    "login", "signin", "verify", "account", "secure", "update", "password",
    "invoice", "payment", "bank", "confirm", "suspend", "locked", "webscr",
    "appleid", "paypal", "amazon", "netflix", "microsoft", "office365",
    "docusign", "dropbox", "whatsapp",
]

LOGIN_KEYWORDS = [
    "login", "signin", "log-in", "sign-in", "authenticate", "password", "credential"
]

SECURE_KEYWORDS = [
    "secure", "verify", "confirm", "update", "unlock", "suspend", "locked", "account"
]

URL_RE = re.compile(r'''(?:https?://[^\s<>"']+|www\.[^\s<>"']+)''', re.IGNORECASE)
IP_RE = re.compile(r"^\d{1,3}(?:\.\d{1,3}){3}$")
IP_IN_TEXT_RE = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")
HEADER_RE = re.compile(
    r"^(from|to|subject|received|return-path|mime-version):",
    re.IGNORECASE | re.MULTILINE,
)
SCRIPT_RE = re.compile(r"<script|<iframe|javascript:", re.IGNORECASE)
PUNCT_CHARS = set("!@#$%^&*()_+[]{}|;:',<>?/\\")


def shannon_entropy(s: str) -> float:
    if not s:
        return 0.0

    counts = {}
    for ch in s:
        counts[ch] = counts.get(ch, 0) + 1

    n = len(s)
    entropy = 0.0
    for count in counts.values():
        p = count / n
        entropy -= p * math.log2(p)
    return entropy


def normalize_url(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return "http://"
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        return "http://" + url
    return url


def host_from_url(url: str) -> str:
    try:
        return (urlparse(normalize_url(url)).hostname or "").lower()
    except Exception:
        return ""


def domain_parts(host: str):
    return [part for part in host.split(".") if part]


def tld_from_parts(parts):
    return parts[-1] if parts else ""


def extract_urls(text: str):
    urls = []
    for match in URL_RE.finditer(text or ""):
        url = match.group(0).strip(".,;!?()[]{}<>\"'")
        if url.lower().startswith("www."):
            url = "http://" + url
        if url:
            urls.append(url)
    return urls


def url_features(raw: str):
    url = normalize_url(raw.split()[0] if raw else "")
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    netloc = parsed.netloc or ""
    host_no_www = host[4:] if host.startswith("www.") else host
    parts_sub = domain_parts(host_no_www)
    parts = domain_parts(host)
    tld = tld_from_parts(parts)
    lower = raw.lower()
    is_ip = 1 if host and IP_RE.match(host) else 0

    return {
        "length": len(raw),
        "https": 1 if parsed.scheme == "https" else 0,
        "has_at": 1 if ("@" in netloc or "@" in raw) else 0,
        "ip_address": is_ip,
        "subdomain_count": 0 if is_ip else max(0, len(parts_sub) - 2),
        "domain_length": len(host),
        "tld_suspicious": 1 if tld in SUSPICIOUS_TLDS else 0,
        "url_count": 1,
        "keyword_count": sum(lower.count(k) for k in KEYWORDS),
        "digit_count": sum(1 for c in raw if c.isdigit()),
        "hyphen_count": raw.count("-"),
        "entropy": shannon_entropy(raw),
        "has_login_keyword": 1 if any(k in lower for k in LOGIN_KEYWORDS) else 0,
        "has_secure_keyword": 1 if any(k in lower for k in SECURE_KEYWORDS) else 0,
        "excessive_punctuation": sum(1 for c in raw if c in PUNCT_CHARS),
        "email_header_like": 0,
        "body_html_script": 1 if SCRIPT_RE.search(raw) else 0,
    }


def email_features(text: str):
    urls = extract_urls(text)
    hosts = [host_from_url(u) for u in urls]
    hosts = [h for h in hosts if h]
    lower = text.lower()

    https = 1 if any(u.lower().startswith("https://") for u in urls) else 0
    ip_address = 1 if any(IP_RE.match(h) for h in hosts) or bool(IP_IN_TEXT_RE.search(text)) else 0

    subdomain_count = 0
    domain_length = 0
    tld_suspicious = 0

    for host in hosts:
        host_no_www = host[4:] if host.startswith("www.") else host
        parts_sub = domain_parts(host_no_www)
        parts = domain_parts(host)
        if not IP_RE.match(host):
            subdomain_count = max(subdomain_count, max(0, len(parts_sub) - 2))
        domain_length = max(domain_length, len(host))
        if tld_from_parts(parts) in SUSPICIOUS_TLDS:
            tld_suspicious = 1

    return {
        "length": len(text),
        "https": https,
        "has_at": 1 if "@" in text else 0,
        "ip_address": ip_address,
        "subdomain_count": subdomain_count,
        "domain_length": domain_length,
        "tld_suspicious": tld_suspicious,
        "url_count": len(urls),
        "keyword_count": sum(lower.count(k) for k in KEYWORDS),
        "digit_count": sum(1 for c in text if c.isdigit()),
        "hyphen_count": text.count("-"),
        "entropy": shannon_entropy(text),
        "has_login_keyword": 1 if any(k in lower for k in LOGIN_KEYWORDS) else 0,
        "has_secure_keyword": 1 if any(k in lower for k in SECURE_KEYWORDS) else 0,
        "excessive_punctuation": sum(1 for c in text if c in PUNCT_CHARS),
        "email_header_like": 1 if HEADER_RE.search(text) else 0,
        "body_html_script": 1 if SCRIPT_RE.search(text) else 0,
    }


def extract_features(content: str, content_type: str = "auto"):
    content = (content or "").strip()

    if content_type not in ("url", "email"):
        content_type = "auto"

    if content_type == "auto":
        lines = content.splitlines()
        first_line = lines[0].strip() if lines else ""
        looks_url = bool(re.match(r"^(https?://|www\.)", first_line, re.IGNORECASE)) or (
            " " not in first_line and "." in first_line and len(lines) == 1
        )
        content_type = "url" if looks_url else "email"

    if content_type == "url":
        features = url_features(content)
    else:
        features = email_features(content)

    values = [float(features[name]) for name in FEATURE_NAMES]
    return features, values, content_type