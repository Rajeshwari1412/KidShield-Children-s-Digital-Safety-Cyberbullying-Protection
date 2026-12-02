"""SSRF-hardened URL & phishing safety analyzer for KidShield."""

from __future__ import annotations

import ipaddress
import re
import socket
from dataclasses import dataclass
from urllib.parse import urlparse

import httpx

from app.core.config import get_settings

KNOWN_BRANDS = (
    "google.com",
    "youtube.com",
    "roblox.com",
    "minecraft.net",
    "discord.com",
    "instagram.com",
    "microsoft.com",
    "apple.com",
    "paypal.com",
    "amazon.com",
    "khanacademy.org",
    "sbi.co.in",
    "hdfcbank.com",
    "icicibank.com",
    "paytm.com",
    "phonepe.com",
    "linkedin.com",
    "naukri.com",
    "indeed.com",
    "npci.org.in",
    "uidai.gov.in",
    "incometax.gov.in",
)

URL_SHORTENERS = {
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "rb.gy",
    "is.gd",
    "cutt.ly",
    "shorturl.at",
    "goo.gl",
    "ow.ly",
}

RISKY_TLDS = {".tk", ".ml", ".ga", ".cf", ".gq", ".xyz", ".top", ".click", ".zip", ".mov"}
PHISHING_KEYWORDS = (
    "login",
    "signin",
    "verify",
    "password",
    "otp",
    "kyc-update",
    "upi-refund",
    "claim-cashback",
    "job-fee",
    "digital-arrest",
    "anydesk",
    "free-robux",
    "free-gems",
    "claim-prize",
    "gift-card",
    "bank-update",
    "account-suspended",
)

PRIVATE_HOSTNAMES = {"localhost", "localhost.localdomain", "metadata.google.internal"}


@dataclass
class UrlCheckResult:
    normalized_host: str
    scheme: str
    sanitized_path_summary: str
    risk_classification: str  # low_risk | suspicious | high_risk | unknown
    indicators: list[str]
    tls_checked: bool
    explanation: str
    recommended_actions: list[str]
    disclaimer: str


def _is_forbidden_ip(ip_str: str) -> bool:
    try:
        ip = ipaddress.ip_address(ip_str)
    except ValueError:
        # Catch decimal/hex/octal obfuscated IPv4 literals (e.g. 2130706433, 0x7f000001)
        try:
            packed = socket.inet_aton(ip_str)
            ip = ipaddress.ip_address(packed)
        except OSError:
            return False

    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        if _is_forbidden_ip(str(ip.ipv4_mapped)):
            return True

    return (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_multicast
        or ip.is_reserved
        or ip.is_unspecified
    )


def _levenshtein(a: str, b: str) -> int:
    if len(a) < len(b):
        return _levenshtein(b, a)
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a):
        curr = [i + 1]
        for j, cb in enumerate(b):
            curr.append(min(prev[j + 1] + 1, curr[j] + 1, prev[j] + (ca != cb)))
        prev = curr
    return prev[-1]


def _normalize_homoglyphs(label: str) -> str:
    return (
        label.replace("0", "o")
        .replace("1", "l")
        .replace("3", "e")
        .replace("5", "s")
        .replace("rn", "m")
    )


def _check_brand_lookalike(host: str) -> str | None:
    parts = host.split(".")
    if len(parts) < 2:
        return None
    registrable = ".".join(parts[-2:])
    sld = parts[-2]
    norm_sld = _normalize_homoglyphs(sld)

    for brand in KNOWN_BRANDS:
        brand_sld = brand.split(".")[0]
        if registrable == brand:
            return None
        # Misleading subdomain containing a known brand
        if len(parts) > 2 and brand_sld in parts[:-2]:
            return f"misleading_subdomain_mimics:{brand}"
        # Typosquatting / homoglyph match
        if norm_sld == brand_sld and sld != brand_sld:
            return f"homoglyph_lookalike:{brand}"
        if 1 <= _levenshtein(norm_sld, brand_sld) <= 2 and len(brand_sld) >= 5:
            return f"typosquatting_lookalike:{brand}"
        if brand_sld in norm_sld and registrable != brand and len(norm_sld) > len(brand_sld):
            return f"brand_impersonation_domain:{brand}"
    return None


def _resolve_and_validate_public_ips(host: str) -> tuple[bool, list[str]]:
    """Resolve host and reject any private, loopback, link-local, or metadata IP."""
    try:
        infos = socket.getaddrinfo(host, None, proto=socket.IPPROTO_TCP)
    except OSError:
        return False, []
    ips = sorted({info[4][0] for info in infos if info[4]})
    if not ips:
        return False, []
    for ip in ips:
        if _is_forbidden_ip(ip):
            return False, ips
    return True, ips


def analyze_url_safety(raw_url: str) -> UrlCheckResult:
    settings = get_settings()
    candidate = raw_url.strip()
    if not candidate:
        raise ValueError("URL cannot be empty.")

    if "://" not in candidate and not candidate.lower().startswith(("javascript:", "data:")):
        candidate = "https://" + candidate

    parsed = urlparse(candidate)
    scheme = (parsed.scheme or "").lower()
    raw_host = (parsed.hostname or "").lower().strip(".")
    sanitized_path = (parsed.path or "/")[:120] or "/"

    indicators: list[str] = []
    high_risk = False
    suspicious = False

    if scheme not in {"http", "https"}:
        indicators.append(f"unsafe_or_unsupported_scheme:{scheme or 'none'}")
        return UrlCheckResult(
            normalized_host=raw_host or "invalid",
            scheme=scheme or "unknown",
            sanitized_path_summary="/",
            risk_classification="high_risk",
            indicators=indicators,
            tls_checked=False,
            explanation=(
                "This link uses an unusual or unsafe link format rather than a standard website "
                "address. Do not open it."
            ),
            recommended_actions=[
                "Do not click or open this link.",
                "Ask a parent, guardian, or teacher if you are unsure where it came from.",
            ],
            disclaimer="KidShield never opens links in your browser during a check.",
        )

    if not raw_host:
        raise ValueError("Please enter a valid web address with a domain name.")

    if parsed.username or parsed.password or "@" in parsed.netloc:
        indicators.append("embedded_userinfo_at_symbol")
        high_risk = True

    if (
        raw_host in PRIVATE_HOSTNAMES
        or raw_host.endswith((".local", ".internal", ".localhost"))
        or _is_forbidden_ip(raw_host)
    ):
        indicators.append("blocked_internal_or_local_destination")
        return UrlCheckResult(
            normalized_host=raw_host,
            scheme=scheme,
            sanitized_path_summary=sanitized_path,
            risk_classification="high_risk",
            indicators=indicators,
            tls_checked=False,
            explanation=(
                "This link points to a private, local, or restricted network address, which is not a "
                "normal public website and is blocked for your safety."
            ),
            recommended_actions=[
                "Do not open this link.",
                "Report it if someone sent it asking you to run or verify something.",
            ],
            disclaimer="Blocked automatically by KidShield SSRF protection.",
        )

    # IP-literal public address check
    try:
        ipaddress.ip_address(raw_host)
        indicators.append("ip_address_instead_of_domain")
        suspicious = True
    except ValueError:
        pass

    if "xn--" in raw_host:
        indicators.append("punycode_internationalized_domain")
        suspicious = True

    if raw_host.count(".") >= 3:
        indicators.append("excessive_subdomains")
        suspicious = True

    if any(raw_host.endswith(tld) for tld in RISKY_TLDS):
        indicators.append("high_abuse_risk_tld")
        suspicious = True

    if raw_host in URL_SHORTENERS:
        indicators.append("url_shortener_obscures_destination")
        suspicious = True

    if parsed.port and parsed.port not in {80, 443}:
        indicators.append(f"unusual_port:{parsed.port}")
        suspicious = True

    if len(candidate) > 120:
        indicators.append("unusually_long_url")
        suspicious = True

    if "%" in parsed.path or "%00" in candidate:
        indicators.append("percent_encoded_path_obfuscation")
        suspicious = True

    brand_issue = _check_brand_lookalike(raw_host)
    if brand_issue:
        indicators.append(brand_issue)
        high_risk = True

    lowered_no_query = f"{raw_host}{sanitized_path}".lower()
    matched_kw = [kw for kw in PHISHING_KEYWORDS if kw in lowered_no_query]
    if matched_kw:
        indicators.append("phishing_keywords:" + ",".join(matched_kw[:3]))
        suspicious = True
        if brand_issue or "ip_address_instead_of_domain" in indicators:
            high_risk = True

    if scheme == "http":
        indicators.append("unencrypted_http_scheme")
        if matched_kw:
            high_risk = True

    tls_checked = False
    live_verified = False

    # Optional SSRF-hardened live HEAD inspection (off by default unless enabled)
    if settings.URL_ENABLE_LIVE_HEAD_CHECK and not high_risk:
        safe_dns, _ = _resolve_and_validate_public_ips(raw_host)
        if not safe_dns:
            indicators.append("dns_unresolved_or_unsafe_ip")
        else:
            try:
                with httpx.Client(
                    timeout=settings.URL_CHECK_TIMEOUT_SECONDS,
                    follow_redirects=False,
                    verify=True,
                ) as client:
                    resp = client.head(f"{scheme}://{raw_host}{sanitized_path}")
                    tls_checked = scheme == "https"
                    if resp.status_code in {301, 302, 303, 307, 308}:
                        loc = resp.headers.get("location", "")
                        loc_host = (urlparse(loc).hostname or "").lower()
                        if loc_host and (
                            loc_host in PRIVATE_HOSTNAMES or _is_forbidden_ip(loc_host)
                        ):
                            indicators.append("unsafe_redirect_target")
                            high_risk = True
                        else:
                            indicators.append("external_redirect_detected")
                            suspicious = True
                    elif resp.status_code < 400:
                        live_verified = True
            except httpx.HTTPError:
                indicators.append("live_check_unreachable")

    if high_risk:
        classification = "high_risk"
        explanation = (
            "This link shows strong warning signs of impersonation or phishing. Even if a site uses "
            "HTTPS (a padlock icon), scammers can still make fake pages look real."
        )
        actions = [
            "Do not open this link or enter any passwords, OTPs, or personal information.",
            "Show the message and link to a parent, guardian, or teacher.",
            "Block or report the sender if you do not recognize them.",
        ]
    elif suspicious:
        classification = "suspicious"
        explanation = (
            "This link has unusual patterns (such as tricky subdomains, keywords, or an unfamiliar "
            "ending). Please double-check with a trusted adult before opening it."
        )
        actions = [
            "Pause before clicking—do not type passwords or personal details.",
            "Ask a parent, guardian, or teacher to confirm if the website is genuine.",
        ]
    elif live_verified:
        classification = "low_risk"
        explanation = (
            "No structural phishing signs were found and the public server responded normally. "
            "However, HTTPS alone never guarantees a site is completely safe—only trust links from "
            "people or schools you know."
        )
        actions = [
            "Verify that you expected this link from someone you trust.",
            "Never share passwords or personal details on unfamiliar pages.",
        ]
    else:
        classification = "unknown"
        indicators.append("live_destination_not_verified")
        explanation = (
            "No obvious structural tricks were spotted in this link, but KidShield could not verify "
            "the live website, so its safety is unknown. Having HTTPS never proves a link is safe."
        )
        actions = [
            "Treat unverified links cautiously—ask a parent or teacher before opening.",
            "Never enter passwords, OTP codes, or personal details if you are unsure.",
        ]

    return UrlCheckResult(
        normalized_host=raw_host,
        scheme=scheme,
        sanitized_path_summary=sanitized_path,
        risk_classification=classification,
        indicators=indicators,
        tls_checked=tls_checked,
        explanation=explanation,
        recommended_actions=actions,
        disclaimer=(
            "KidShield inspects links safely without opening them in your browser and never treats "
            "HTTPS as proof that a website is safe."
        ),
    )
