import ipaddress
from ipaddress import IPv4Network, IPv6Network

from fastapi import HTTPException

from app.core.database import SessionLocal
from app.models.network_config import NetworkConfig

Network = IPv4Network | IPv6Network
MAX_SCAN_ADDRESSES = 4096


def _configured_network() -> Network:
    db = SessionLocal()
    try:
        config = db.query(NetworkConfig).filter(
            NetworkConfig.is_active.is_(True)
        ).first()
        if config is None:
            raise HTTPException(
                status_code=409,
                detail="Configurez et activez un réseau autorisé avant tout diagnostic.",
            )
        try:
            return ipaddress.ip_network(config.network_cidr, strict=False)
        except ValueError as exc:
            raise HTTPException(
                status_code=500,
                detail="Le CIDR du réseau actif est invalide.",
            ) from exc
    finally:
        db.close()


def validate_authorized_cidr(requested_cidr: str | None = None) -> str:
    configured = _configured_network()
    if requested_cidr is None:
        network = configured
    else:
        try:
            network = ipaddress.ip_network(requested_cidr, strict=False)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail="CIDR invalide.") from exc
        if network.version != configured.version or not network.subnet_of(configured):
            raise HTTPException(
                status_code=403,
                detail="La plage demandée doit être incluse dans le réseau actif autorisé.",
            )

    if network.num_addresses > MAX_SCAN_ADDRESSES:
        raise HTTPException(
            status_code=422,
            detail=f"Limite de portée : {MAX_SCAN_ADDRESSES} adresses par diagnostic.",
        )
    return str(network)


def validate_authorized_target(target: str) -> str:
    try:
        address = ipaddress.ip_address(target)
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail="Les diagnostics actifs exigent une adresse IP littérale.",
        ) from exc

    if address not in _configured_network():
        raise HTTPException(
            status_code=403,
            detail="La cible n'appartient pas au réseau actif autorisé.",
        )
    return str(address)
