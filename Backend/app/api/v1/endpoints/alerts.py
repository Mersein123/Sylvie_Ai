from fastapi import APIRouter, HTTPException
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel

router = APIRouter()

class AlertResponse(BaseModel):
    id: int
    severity: str
    message: str
    timestamp: str
    resolved: bool
    device: Optional[str] = None
    device_id: Optional[str] = None
    details: Optional[str] = None

@router.get("/")
async def get_alerts(resolved: Optional[bool] = None):
    """Récupère toutes les alertes"""
    # Données de test
    alerts = [
        {
            "id": 1,
            "severity": "critical",
            "message": "Switch Core 01 hors ligne",
            "timestamp": datetime.now().isoformat(),
            "resolved": False,
            "device": "switch-core-01",
            "details": "Aucune réponse aux requêtes ICMP depuis 5 minutes"
        },
        {
            "id": 2,
            "severity": "warning",
            "message": "CPU élevée sur le Firewall (85%)",
            "timestamp": datetime.now().isoformat(),
            "resolved": False,
            "device": "firewall-paloalto",
            "details": "Le CPU dépasse le seuil de 80% depuis 10 minutes"
        },
        {
            "id": 3,
            "severity": "info",
            "message": "Mise à jour firmware disponible",
            "timestamp": datetime.now().isoformat(),
            "resolved": True,
            "device": "router-edge-01",
            "details": "Nouvelle version 7.13 disponible"
        }
    ]
    
    if resolved is not None:
        alerts = [a for a in alerts if a["resolved"] == resolved]
    
    return {"alerts": alerts}

@router.post("/resolve/{alert_id}")
async def resolve_alert(alert_id: int):
    """Marque une alerte comme résolue"""
    return {
        "status": "success",
        "message": f"Alerte {alert_id} résolue",
        "resolved_at": datetime.now().isoformat()
    }