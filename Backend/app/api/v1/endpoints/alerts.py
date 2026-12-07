from fastapi import APIRouter, Depends, HTTPException
from typing import Optional
from uuid import UUID

from app.services.metrics.history_service import HistoryService
from app.core.security import require_roles

router = APIRouter()

@router.get("/")
async def get_alerts(resolved: Optional[bool] = None):
    """Récupère toutes les alertes"""
    history = HistoryService()
    try:
        alerts = history.get_alerts(resolved=resolved, limit=100)
        return {
            "alerts": [
                {
                    "id": str(alert.id),
                    "severity": alert.severity,
                    "message": alert.message,
                    "timestamp": alert.created_at.isoformat() if alert.created_at else None,
                    "resolved": alert.resolved,
                    "device": alert.device_hostname or alert.device_ip,
                    "device_id": alert.device_ip,
                    "details": alert.details,
                }
                for alert in alerts
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail="Impossible de récupérer les alertes") from e
    finally:
        history.close()

@router.post(
    "/resolve/{alert_id}",
    dependencies=[Depends(require_roles("admin", "operator"))],
)
async def resolve_alert(alert_id: UUID):
    """Marque une alerte comme résolue"""
    history = HistoryService()
    try:
        alert = history.resolve_alert(str(alert_id), resolved_by="user")
        if not alert:
            raise HTTPException(status_code=404, detail="Alerte non trouvée")
        return {
            "status": "success",
            "message": f"Alerte {alert_id} résolue",
            "resolved_at": alert.resolved_at.isoformat() if alert.resolved_at else None,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail="Impossible de résoudre l'alerte") from e
    finally:
        history.close()