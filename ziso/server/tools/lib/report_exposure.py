"""Report-only exposure metadata; never infer reachability from finding prose.

Callers supply trusted operator/asset metadata separately from agent findings.
Source labels describe provenance, not authentication. Agent/tool arguments must
not populate this mapping.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping

EXPOSURES = frozenset(("public", "internal", "restricted", "unknown"))
SOURCES = frozenset(("operator", "asset_metadata"))
SEVERITY_PRIORITIES = (("critical", 1), ("high", 2), ("medium", 3), ("low", 4),
                       ("info", 4), ("informational", 4))
PRIORITY_POLICY = (
    "Remediation priority is separate from technical severity: critical=P1, high=P2, "
    "medium=P3, low/informational=P4 (P1 is most urgent). Confirmed public exposure "
    "raises priority one level, capped at P1. Internal, restricted, and unknown "
    "exposure retain the severity-based priority; unknown exposure requires "
    "reachability review, never an assumed reduction. Unsupported severity requires "
    "manual review. Exposure is accepted only from separately supplied operator or "
    "asset metadata, not inferred from URLs, IPs, evidence, or agent assertions."
)


def _text(value: object) -> str:
    return value.strip().lower() if isinstance(value, str) else ""


def finding_key(finding: Mapping) -> str:
    """Expose a stable metadata key even for legacy findings without IDs."""
    for field in ("id", "finding_id"):
        value = finding.get(field)
        if isinstance(value, (str, int)) and not isinstance(value, bool) and str(value).strip():
            return str(value)
    identity = (finding.get("type") or finding.get("class"), finding.get("title"),
                finding.get("endpoint") or finding.get("target"),
                finding.get("description") or finding.get("evidence"))
    digest = hashlib.sha256(json.dumps(identity, sort_keys=True, default=str).encode()).hexdigest()
    return "legacy-" + digest


def _metadata(finding: Mapping, metadata: Mapping) -> Mapping:
    """Explicit finding overrides win, even when invalid or unknown."""
    for section, key in (("findings", finding_key(finding)),
                         ("assets", finding.get("asset_id"))):
        entries = metadata.get(section)
        if isinstance(entries, Mapping) and isinstance(key, (str, int)) and str(key) in entries:
            entry = entries[str(key)]
            return entry if isinstance(entry, Mapping) else {}
    return {}


def report_finding(finding: Mapping, exposure_metadata: Mapping | None = None) -> dict:
    """Return a report copy without changing severity or original evidence.

    Recompute exposure and priority from the trusted input channel; never trust
    derived labels embedded in an agent finding or a previously exported report.
    """
    metadata = exposure_metadata if isinstance(exposure_metadata, Mapping) else {}
    entry = _metadata(finding, metadata)
    source, exposure = _text(entry.get("source")), _text(entry.get("exposure"))
    if source not in SOURCES or exposure not in EXPOSURES:
        source, exposure = "unknown", "unknown"
    base = dict(SEVERITY_PRIORITIES).get(_text(finding.get("severity")))
    if base is None:
        priority = "review"
        reason = "Technical severity is missing or unsupported; manual prioritization is required."
    elif exposure == "public":
        priority = f"P{max(1, base - 1)}"
        reason = f"Confirmed public exposure: P{base} raised one level, capped at P1."
    else:
        priority = f"P{base}"
        reason = (
            "Exposure is unknown: retain severity-based priority and validate reachability."
            if exposure == "unknown" else
            f"Confirmed {exposure} exposure: retain severity-based priority; no automatic downgrade."
        )
    return {**finding, "report_id": finding_key(finding), "exposure": exposure, "exposure_source": source,
            "remediation_priority": priority, "remediation_priority_reason": reason}


def load_metadata(path) -> dict:
    """Load an explicitly selected operator file, rejecting malformed JSON."""
    from pathlib import Path

    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Exposure metadata must be a JSON object")
    for section in ("findings", "assets"):
        if section in data and not isinstance(data[section], dict):
            raise ValueError(f"Exposure metadata '{section}' must be an object")
    return data
