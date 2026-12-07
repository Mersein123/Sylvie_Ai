from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from typing import Optional
from datetime import datetime
from app.services.network.topology import TopologyService
from app.core.security import require_roles
from app.core.network_scope import validate_authorized_cidr

router = APIRouter()
topology_service = TopologyService()

@router.post("/discover", dependencies=[Depends(require_roles("admin", "operator"))])
async def discover_topology(
    network_cidr: Optional[str] = None,
    deep_scan: bool = False,
    background_tasks: BackgroundTasks = None
):
    """
    Découvre la topologie du réseau
    
    - network_cidr: Réseau à scanner (ex: 192.168.1.0/24)
    - deep_scan: Scan approfondi (traceroute)
    """
    try:
        network_cidr = validate_authorized_cidr(network_cidr)
        result = await topology_service.discover_topology(network_cidr, deep_scan)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status")
async def get_topology_status():
    """Retourne le statut de la topologie"""
    return topology_service.get_topology_status()

@router.get("/graph")
async def get_topology_graph():
    """Récupère le graphe de la topologie (JSON)"""
    return topology_service._graph_to_json()

@router.get("/device/{device_ip}/connections")
async def get_device_connections(device_ip: str):
    """Récupère les connexions d'un appareil"""
    connections = topology_service.get_device_connections(device_ip)
    if not connections:
        raise HTTPException(status_code=404, detail="Appareil non trouvé")
    return {
        "device_ip": device_ip,
        "connections": connections
    }

@router.get("/subnets")
async def get_subnet_analysis():
    """Analyse des sous-réseaux"""
    return topology_service.get_subnet_analysis()

@router.get("/analysis")
async def get_topology_analysis():
    """Analyse détaillée de la topologie"""
    analysis = topology_service._analyze_topology()
    return analysis