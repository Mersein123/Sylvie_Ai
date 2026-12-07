from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from pydantic import BaseModel
import asyncio
import logging

from app.services.network.monitor import NetworkMonitor
from app.services.network.discovery import NetworkDiscovery
from app.services.metrics.history_service import HistoryService
from app.core.security import require_roles
from app.core.network_scope import validate_authorized_cidr

logger = logging.getLogger(__name__)

router = APIRouter()

# Instances globales
monitor = NetworkMonitor()
discovery = NetworkDiscovery()
monitoring_task: Optional[asyncio.Task] = None

# ============================================================
# MODÈLES PYDANTIC
# ============================================================

class StartMonitoringResponse(BaseModel):
    status: str
    message: str
    network_cidr: Optional[str] = None

class MetricsResponse(BaseModel):
    device_ip: str
    device_hostname: Optional[str] = None
    timestamp: str
    rtt_avg: Optional[float] = None
    rtt_min: Optional[float] = None
    rtt_max: Optional[float] = None
    packet_loss: Optional[float] = None
    status: str

# ============================================================
# ENDPOINTS DE MONITORING
# ============================================================

@router.post(
    "/start",
    response_model=StartMonitoringResponse,
    dependencies=[Depends(require_roles("admin", "operator"))],
)
async def start_monitoring(network_cidr: Optional[str] = None):
    """Démarre la surveillance continue du réseau"""
    global monitoring_task
    network_cidr = validate_authorized_cidr(network_cidr)
    
    if monitoring_task and not monitoring_task.done():
        return StartMonitoringResponse(
            status="already_running",
            message="Le monitoring est déjà en cours",
            network_cidr=network_cidr
        )
    
    try:
        monitoring_task = asyncio.create_task(monitor.start_monitoring(network_cidr))
        logger.info(f"✅ Monitoring démarré sur le réseau: {network_cidr or 'auto-détecté'}")
        
        return StartMonitoringResponse(
            status="started",
            message="Monitoring réseau démarré avec succès",
            network_cidr=network_cidr
        )
    except Exception as e:
        logger.error(f"❌ Erreur démarrage monitoring: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/stop", dependencies=[Depends(require_roles("admin", "operator"))])
async def stop_monitoring():
    """Arrête la surveillance continue du réseau"""
    global monitoring_task
    
    try:
        monitor.stop_monitoring()
        
        if monitoring_task and not monitoring_task.done():
            monitoring_task.cancel()
            monitoring_task = None
        
        logger.info("⏹️ Monitoring arrêté")
        return {
            "status": "stopped",
            "message": "Monitoring réseau arrêté avec succès",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Erreur arrêt monitoring: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status")
async def get_monitoring_status():
    """Retourne le statut actuel du réseau"""
    try:
        status = monitor.get_status()
        status.update({
            "is_running": monitoring_task is not None and not monitoring_task.done(),
            "timestamp": datetime.now().isoformat()
        })
        return status
    except Exception as e:
        logger.error(f"❌ Erreur récupération statut: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/discover", dependencies=[Depends(require_roles("admin", "operator"))])
async def discover_network(network_cidr: Optional[str] = None):
    """Découvre le réseau une fois (scan unique)"""
    try:
        network_cidr = validate_authorized_cidr(network_cidr)
        logger.info(f"🔍 Découverte du réseau: {network_cidr or 'auto-détecté'}")
        result = await discovery.discover_network(network_cidr)
        result["scan_type"] = "unique"
        result["timestamp"] = datetime.now().isoformat()
        return result
    except Exception as e:
        logger.error(f"❌ Erreur découverte réseau: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/rediscover", dependencies=[Depends(require_roles("admin", "operator"))])
async def rediscover_network(network_cidr: Optional[str] = None):
    """Redécouvre le réseau et ajoute les nouveaux appareils"""
    try:
        network_cidr = validate_authorized_cidr(network_cidr)
        logger.info(f"🔄 Redécouverte du réseau: {network_cidr or 'auto-détecté'}")
        result = await monitor.rediscover_network(network_cidr)
        result["scan_type"] = "rediscover"
        result["timestamp"] = datetime.now().isoformat()
        return result
    except Exception as e:
        logger.error(f"❌ Erreur redécouverte réseau: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/alerts")
async def get_alerts(
    limit: int = 50,
    severity: Optional[str] = None,
    resolved: Optional[bool] = None
):
    """Récupère les alertes récentes avec filtres"""
    try:
        alerts = monitor.alerts if monitor.alerts else []
        
        if severity:
            alerts = [a for a in alerts if a.get("severity") == severity]
        
        if resolved is not None:
            alerts = [a for a in alerts if a.get("resolved", False) == resolved]
        
        alerts = alerts[-limit:]
        
        return {
            "total": len(monitor.alerts) if monitor.alerts else 0,
            "filtered_total": len(alerts),
            "alerts": alerts,
            "filters": {
                "severity": severity,
                "resolved": resolved,
                "limit": limit
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Erreur récupération alertes: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/network-info")
async def get_network_info():
    """Récupère les informations réseau complètes"""
    try:
        info = discovery.get_network_info()
        info["timestamp"] = datetime.now().isoformat()
        return info
    except Exception as e:
        logger.error(f"❌ Erreur récupération infos réseau: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/devices")
async def get_devices(
    status: Optional[str] = None,
    device_type: Optional[str] = None
):
    """Récupère la liste des appareils avec filtres"""
    try:
        devices = monitor.devices if monitor.devices else {}
        
        if status:
            devices = {ip: d for ip, d in devices.items() if d.get("status") == status}
        
        if device_type:
            devices = {ip: d for ip, d in devices.items() if d.get("device_type") == device_type}
        
        online = sum(1 for d in devices.values() if d.get("status") == "online")
        offline = sum(1 for d in devices.values() if d.get("status") == "offline")
        degraded = sum(1 for d in devices.values() if d.get("status") == "degraded")
        
        return {
            "total_devices": len(devices),
            "online": online,
            "offline": offline,
            "degraded": degraded,
            "devices": devices,
            "filters": {
                "status": status,
                "device_type": device_type
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Erreur récupération appareils: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/device/{ip}")
async def get_device_details(ip: str):
    """Récupère les détails d'un appareil spécifique"""
    try:
        if ip not in monitor.devices:
            raise HTTPException(status_code=404, detail=f"Appareil {ip} non trouvé")
        
        device = monitor.devices[ip]
        device["timestamp"] = datetime.now().isoformat()
        return device
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Erreur récupération appareil {ip}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats")
async def get_monitoring_stats():
    """Retourne des statistiques avancées du monitoring"""
    try:
        devices = monitor.devices if monitor.devices else {}
        alerts = monitor.alerts if monitor.alerts else []
        
        device_types = {}
        for device in devices.values():
            dtype = device.get("device_type", "unknown")
            if dtype not in device_types:
                device_types[dtype] = 0
            device_types[dtype] += 1
        
        alert_severity = {}
        for alert in alerts:
            severity = alert.get("severity", "info")
            if severity not in alert_severity:
                alert_severity[severity] = 0
            alert_severity[severity] += 1
        
        return {
            "total_devices": len(devices),
            "device_types": device_types,
            "total_alerts": len(alerts),
            "alert_severity": alert_severity,
            "unresolved_alerts": sum(1 for a in alerts if not a.get("resolved", False)),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Erreur récupération stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================
# ENDPOINTS D'HISTORIQUE
# ============================================================

@router.get("/metrics")
async def get_metrics(
    device_ip: Optional[str] = None,
    hours: int = 24,
    limit: int = 100,
    offset: int = 0
):
    """Récupère l'historique des métriques"""
    history = HistoryService()
    try:
        start_time = datetime.now() - timedelta(hours=hours)
        metrics = history.get_metrics(
            device_ip=device_ip,
            start_time=start_time,
            limit=limit,
            offset=offset
        )
        return {
            "total": len(metrics),
            "metrics": [m.to_dict() for m in metrics],
            "filters": {
                "device_ip": device_ip,
                "hours": hours,
                "limit": limit,
                "offset": offset
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Erreur récupération métriques: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        history.close()

@router.get("/metrics/aggregated")
async def get_metrics_aggregated(
    device_ip: str,
    period: str = "hour",
    hours: int = 24
):
    """Récupère les métriques agrégées par période"""
    history = HistoryService()
    try:
        metrics = history.get_metrics_aggregated(device_ip, period, hours)
        return {
            "device_ip": device_ip,
            "period": period,
            "hours": hours,
            "data": metrics,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Erreur récupération métriques agrégées: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        history.close()

@router.get("/stats/{device_ip}")
async def get_device_stats(
    device_ip: str,
    hours: int = 24
):
    """Récupère les statistiques d'un appareil"""
    history = HistoryService()
    try:
        stats = history.get_stats(device_ip, hours)
        return {
            "device_ip": device_ip,
            "hours": hours,
            "stats": stats,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Erreur récupération stats appareil: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        history.close()

@router.get("/history/alerts")
async def get_history_alerts(
    device_ip: Optional[str] = None,
    severity: Optional[str] = None,
    resolved: Optional[bool] = None,
    limit: int = 50
):
    """Récupère l'historique des alertes"""
    history = HistoryService()
    try:
        alerts = history.get_alerts(device_ip, severity, resolved, limit)
        return {
            "total": len(alerts),
            "alerts": [a.to_dict() for a in alerts],
            "filters": {
                "device_ip": device_ip,
                "severity": severity,
                "resolved": resolved,
                "limit": limit
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Erreur récupération historique alertes: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        history.close()

@router.post(
    "/history/cleanup",
    dependencies=[Depends(require_roles("admin", "operator"))],
)
async def cleanup_history(days: int = 30):
    """Nettoie l'historique (supprime les données anciennes)"""
    history = HistoryService()
    try:
        result = history.cleanup_old_data(days)
        return {
            "status": "success",
            "deleted": result,
            "days": days,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"❌ Erreur nettoyage historique: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        history.close()

# ============================================================
# ENDPOINT DE TEST
# ============================================================

@router.get("/test")
async def test_monitoring():
    """Endpoint de test pour vérifier le fonctionnement"""
    return {
        "status": "ok",
        "monitor_initialized": monitor is not None,
        "discovery_initialized": discovery is not None,
        "is_running": monitoring_task is not None and not monitoring_task.done(),
        "devices_count": len(monitor.devices) if monitor.devices else 0,
        "alerts_count": len(monitor.alerts) if monitor.alerts else 0,
        "metrics_buffer": len(monitor.metrics_buffer) if hasattr(monitor, 'metrics_buffer') else 0,
        "timestamp": datetime.now().isoformat()
    }