from datetime import datetime
from uuid import uuid4

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from app.api.v1.endpoints import alerts, diagnostics


class FakeAlert:
    def __init__(self, alert_id, resolved=False):
        self.id = alert_id
        self.severity = "warning"
        self.message = "Packet loss detected"
        self.created_at = datetime(2026, 1, 1)
        self.resolved = resolved
        self.device_hostname = "router-1"
        self.device_ip = "192.0.2.10"
        self.details = {"packet_loss": 25}
        self.resolved_at = None


class FakeHistoryService:
    alerts = []
    resolved_alert = None
    closed = False

    def __init__(self):
        self.closed = False
        self.resolve_args = None

    def get_alerts(self, resolved=None, limit=50):
        return self.alerts

    def resolve_alert(self, alert_id, resolved_by):
        self.resolve_args = (alert_id, resolved_by)
        return self.resolved_alert

    def close(self):
        self.closed = True


@pytest.mark.asyncio
async def test_alert_list_uses_persisted_alerts_and_closes_service(monkeypatch):
    record = FakeAlert(uuid4())
    service = FakeHistoryService()
    service.alerts = [record]
    monkeypatch.setattr(alerts, "HistoryService", lambda: service)

    result = await alerts.get_alerts(resolved=False)

    assert result["alerts"] == [{
        "id": str(record.id),
        "severity": "warning",
        "message": "Packet loss detected",
        "timestamp": "2026-01-01T00:00:00",
        "resolved": False,
        "device": "router-1",
        "device_id": "192.0.2.10",
        "details": {"packet_loss": 25},
    }]
    assert service.closed


@pytest.mark.asyncio
async def test_resolve_alert_returns_not_found_for_missing_record(monkeypatch):
    service = FakeHistoryService()
    service.resolved_alert = None
    monkeypatch.setattr(alerts, "HistoryService", lambda: service)

    with pytest.raises(HTTPException) as error:
        await alerts.resolve_alert(uuid4())

    assert error.value.status_code == 404
    assert service.closed


@pytest.mark.asyncio
async def test_resolve_alert_updates_the_persisted_record(monkeypatch):
    record = FakeAlert(uuid4(), resolved=True)
    record.resolved_at = datetime(2026, 1, 2)
    service = FakeHistoryService()
    service.resolved_alert = record
    monkeypatch.setattr(alerts, "HistoryService", lambda: service)

    result = await alerts.resolve_alert(record.id)

    assert result == {
        "status": "success",
        "message": f"Alerte {record.id} résolue",
        "resolved_at": "2026-01-02T00:00:00",
    }
    assert service.resolve_args == (str(record.id), "user")
    assert service.closed


@pytest.mark.asyncio
async def test_diagnostics_history_does_not_invent_results():
    assert await diagnostics.get_diagnostics() == {"diagnostics": []}


def test_diagnostic_requests_reject_unbounded_or_invalid_values():
    with pytest.raises(ValidationError):
        diagnostics.PingRequest(target="127.0.0.1", count=0)

    with pytest.raises(ValidationError):
        diagnostics.TracerouteRequest(target="127.0.0.1", max_hops=31)

    with pytest.raises(ValidationError):
        diagnostics.PortScanRequest(target="127.0.0.1", ports=[0])
