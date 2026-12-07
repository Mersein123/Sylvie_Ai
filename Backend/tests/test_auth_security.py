from pathlib import Path
from uuid import uuid4

import pytest
from argon2 import PasswordHasher
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from pydantic import SecretStr

from app.core.config import settings
from app.core.credentials import (
    clear_encryption_key_cache,
    decrypt_secret,
    encrypt_secret,
)
from app.core.database import get_db
from app.main import app
from app.models.auth import AppUser
from app.models.base import Base
from app.models.network_config import NetworkConfig


@pytest.fixture
def api_client(tmp_path, monkeypatch):
    database_path = tmp_path / "auth-test.db"
    engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    test_session = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    monkeypatch.setattr(
        settings, "SECRET_KEY", SecretStr("test-signing-key-with-adequate-length")
    )

    def override_get_db():
        db = test_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with test_session() as db:
        db.add(AppUser(
            id=uuid4(),
            email="admin@acme.org",
            password_hash=PasswordHasher().hash("valid-password-for-admin"),
            role="admin",
            is_active=True,
        ))
        db.add(AppUser(
            id=uuid4(),
            email="viewer@acme.org",
            password_hash=PasswordHasher().hash("valid-password-for-viewer"),
            role="viewer",
            is_active=True,
        ))
        db.commit()
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_api_requires_authentication(api_client):
    response = api_client.get("/api/v1/diagnostics/tools")

    assert response.status_code == 401


def test_viewer_cannot_run_diagnostics(api_client):
    login = api_client.post(
        "/api/v1/auth/login",
        json={"email": "viewer@acme.org", "password": "valid-password-for-viewer"},
    )
    assert login.status_code == 200, login.text
    token = login.json()["access_token"]

    response = api_client.post(
        "/api/v1/diagnostics/ping",
        json={"target": "127.0.0.1"},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert login.status_code == 200
    assert response.status_code == 403


def test_logout_revokes_the_existing_access_token(api_client):
    login = api_client.post(
        "/api/v1/auth/login",
        json={"email": "admin@acme.org", "password": "valid-password-for-admin"},
    )
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    logout = api_client.post("/api/v1/auth/logout", headers=headers)
    revoked_request = api_client.get("/api/v1/auth/me", headers=headers)

    assert logout.status_code == 200
    assert revoked_request.status_code == 401


def test_admin_invitation_is_one_time_and_role_is_assigned(api_client):
    login = api_client.post(
        "/api/v1/auth/login",
        json={"email": "admin@acme.org", "password": "valid-password-for-admin"},
    )
    assert login.status_code == 200, login.text
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    invitation = api_client.post(
        "/api/v1/auth/invitations",
        json={"email": "new-operator@acme.org", "role": "operator"},
        headers=headers,
    )
    invite_token = invitation.json()["invitation_token"]
    accepted = api_client.post(
        "/api/v1/auth/accept-invitation",
        json={"token": invite_token, "password": "new-secure-password"},
    )
    replay = api_client.post(
        "/api/v1/auth/accept-invitation",
        json={"token": invite_token, "password": "new-secure-password"},
    )

    assert invitation.status_code == 201
    assert accepted.status_code == 201
    assert accepted.json()["user"]["role"] == "operator"
    assert replay.status_code == 400


def test_network_credentials_are_encrypted_and_round_trip(tmp_path, monkeypatch):
    from cryptography.fernet import Fernet

    key_path = Path(tmp_path / "credentials.key")
    key_path.write_bytes(Fernet.generate_key())
    monkeypatch.setattr(
        settings, "CREDENTIALS_ENCRYPTION_KEY_FILE", str(key_path)
    )
    clear_encryption_key_cache()

    stored_value = encrypt_secret("network-device-password")
    config = NetworkConfig(
        id=uuid4(),
        network_cidr="10.20.30.0/24",
        ssh_password="ssh-secret",
        telnet_password="telnet-secret",
        snmp_community="snmp-secret",
    )
    serialized = config.to_dict()

    assert stored_value.startswith("fernet:v1:")
    assert "network-device-password" not in stored_value
    assert encrypt_secret(stored_value) == stored_value
    assert decrypt_secret(stored_value) == "network-device-password"
    assert not {"ssh_password", "telnet_password", "snmp_community"} & serialized.keys()
    assert all(secret not in str(serialized) for secret in (
        "ssh-secret", "telnet-secret", "snmp-secret"
    ))

    clear_encryption_key_cache()
