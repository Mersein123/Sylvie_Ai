from fastapi import APIRouter, HTTPException
from typing import Optional
from datetime import datetime
from app.services.network.monitor import NetworkMonitor
from app.services.network.discovery import NetworkDiscovery

router = APIRouter()

# Instances globales (à gérer avec un singleton en production)
monitor = NetworkMonitor()
discovery = NetworkDiscovery()
monitoring_task = None

@router.post("/start")
async def start_monitoring(network_cidr: Optional[str] = None):
    """Démarre la surveillance continue du réseau"""
    global monitoring_task
    if monitoring_task and not monitoring_task.done():
        return {"status": "already_running", "message": "Le monitoring est déjà en cours"}
    
    import asyncio
    monitoring_task = asyncio.create_task(monitor.start_monitoring(network_cidr))
    return {"status": "started", "message": "Monitoring réseau démarré"}

@router.post("/stop")
async def stop_monitoring():
    """Arrête la surveillance continue"""
    monitor.stop_monitoring()
    return {"status": "stopped", "message": "Monitoring réseau arrêté"}

@router.get("/status")
async def get_monitoring_status():
    """Retourne le statut actuel du réseau"""
    return monitor.get_status()

@router.post("/discover")
async def discover_network(network_cidr: Optional[str] = None):
    """Découvre le réseau une fois"""
    result = await discovery.discover_network(network_cidr)
    return result

@router.post("/rediscover")
async def rediscover_network(network_cidr: Optional[str] = None):
    """Redécouvre le réseau et ajoute les nouveaux appareils"""
    result = await monitor.rediscover_network(network_cidr)
    return result

@router.get("/alerts")
async def get_alerts(limit: int = 50):
    """Récupère les alertes récentes"""
    alerts = monitor.alerts[-limit:] if monitor.alerts else []
    return {
        "total": len(monitor.alerts),
        "alerts": alerts
    }

@router.get("/network-info")
async def get_network_info():
    """Récupère les informations réseau"""
    return discovery.get_network_info()

@router.get("/devices")
async def get_devices(status: Optional[str] = None):
    """Récupère la liste des appareils"""
    devices = monitor.devices
    if status:
        devices = {ip: d for ip, d in devices.items() if d["status"] == status}
    return devices