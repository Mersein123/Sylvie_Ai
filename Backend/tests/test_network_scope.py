import ipaddress

import pytest
from fastapi import HTTPException

from app.core import network_scope


def test_scan_targets_must_be_literals_inside_the_active_cidr(monkeypatch):
    monkeypatch.setattr(
        network_scope,
        "_configured_network",
        lambda: ipaddress.ip_network("10.20.30.0/24"),
    )

    assert network_scope.validate_authorized_target("10.20.30.15") == "10.20.30.15"
    with pytest.raises(HTTPException) as outside:
        network_scope.validate_authorized_target("10.20.31.15")
    with pytest.raises(HTTPException) as hostname:
        network_scope.validate_authorized_target("router.example.org")

    assert outside.value.status_code == 403
    assert hostname.value.status_code == 422


def test_scan_cidrs_must_be_nested_and_below_the_size_limit(monkeypatch):
    monkeypatch.setattr(
        network_scope,
        "_configured_network",
        lambda: ipaddress.ip_network("10.20.0.0/16"),
    )

    assert network_scope.validate_authorized_cidr("10.20.10.0/24") == "10.20.10.0/24"
    with pytest.raises(HTTPException) as outside:
        network_scope.validate_authorized_cidr("10.21.0.0/24")
    with pytest.raises(HTTPException) as too_large:
        network_scope.validate_authorized_cidr()

    assert outside.value.status_code == 403
    assert too_large.value.status_code == 422
