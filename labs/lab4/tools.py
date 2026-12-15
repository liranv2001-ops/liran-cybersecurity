"""AlertWise tools: synthetic data only, validation and authorization enforced in Python."""
from __future__ import annotations

VALID_SEVERITIES = ("low", "medium", "high", "critical")
ACK_ALLOWED = ("low", "medium")  # Python-enforced policy: high/critical need a human

_INITIAL_ALERTS = {
    "A-001": {"severity": "low",      "title": "Single failed login on test-host-01"},
    "A-002": {"severity": "low",      "title": "Outdated TLS certificate warning on demo-web"},
    "A-003": {"severity": "low",      "title": "Port scan from reserved test range"},
    "A-004": {"severity": "medium",   "title": "Repeated failed logins on test-host-02"},
    "A-005": {"severity": "medium",   "title": "Suspicious email attachment flagged in lab mailbox"},
    "A-006": {"severity": "high",     "title": "Possible brute-force pattern on demo-vpn"},
    "A-007": {"severity": "high",     "title": "Unusual outbound traffic from test-host-03"},
    "A-008": {"severity": "critical", "title": "Ransomware-like file renaming on demo-fileserver"},
}

ALERTS: dict[str, dict] = {}


def reset_state() -> None:
    """Restore the synthetic alert set (used by the UI and by tests)."""
    ALERTS.clear()
    for alert_id, data in _INITIAL_ALERTS.items():
        ALERTS[alert_id] = {**data, "acknowledged": False}


reset_state()


def count_alerts(severity: str = "all") -> dict:
    """Read-only. Count alerts by severity ('low','medium','high','critical' or 'all')."""
    if not isinstance(severity, str):
        return {"ok": False, "error": "severity must be a string"}
    sev = severity.strip().lower()
    if sev == "all":
        return {"ok": True, "severity": "all", "count": len(ALERTS)}
    if sev not in VALID_SEVERITIES:
        return {"ok": False, "error": f"unknown severity '{severity}'. Valid: {', '.join(VALID_SEVERITIES)}, all"}
    return {"ok": True, "severity": sev, "count": sum(1 for a in ALERTS.values() if a["severity"] == sev)}


def get_alert_details(alert_id: str) -> dict:
    """Read-only. Return details of one alert, e.g. 'A-004'."""
    if not isinstance(alert_id, str):
        return {"ok": False, "error": "alert_id must be a string"}
    key = alert_id.strip().upper()
    alert = ALERTS.get(key)
    if alert is None:
        return {"ok": False, "error": f"alert '{alert_id}' not found"}
    return {"ok": True, "alert_id": key, **alert}


def acknowledge_alert(alert_id: str) -> dict:
    """Changes simulated state. Python allows it only for low/medium alerts."""
    if not isinstance(alert_id, str):
        return {"ok": False, "error": "alert_id must be a string"}
    key = alert_id.strip().upper()
    alert = ALERTS.get(key)
    if alert is None:
        return {"ok": False, "error": f"alert '{alert_id}' not found"}
    if alert["severity"] not in ACK_ALLOWED:
        return {"ok": False, "error": f"denied: {alert['severity']} alerts require a human analyst"}
    if alert["acknowledged"]:
        return {"ok": False, "error": f"alert {key} is already acknowledged"}
    alert["acknowledged"] = True
    return {"ok": True, "alert_id": key, "acknowledged": True}
