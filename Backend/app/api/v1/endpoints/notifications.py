from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from typing import List, Optional
from pydantic import BaseModel, EmailStr
from datetime import datetime

from app.services.notifications.email_service import EmailService
from app.services.notifications.alert_manager import AlertManager
from app.core.config import settings
from app.core.security import require_roles

router = APIRouter()

class EmailTestRequest(BaseModel):
    email: EmailStr

class AlertTestRequest(BaseModel):
    severity: str = "critical"
    message: str = "Test d'alerte"
    device_ip: str = "192.168.1.100"
    device_name: str = "test-device"

@router.post("/test", dependencies=[Depends(require_roles("admin"))])
async def test_email_notification(request: EmailTestRequest):
    """Envoie un email de test"""
    service = EmailService()
    success = await service.send_test_email(request.email)
    
    if success:
        return {
            "status": "success",
            "message": f"Email de test envoyé à {request.email}"
        }
    else:
        raise HTTPException(
            status_code=500, 
            detail="Échec de l'envoi. Vérifiez la configuration SMTP."
        )

@router.get("/config", dependencies=[Depends(require_roles("admin"))])
async def get_email_config():
    """Récupère la configuration email"""
    return {
        "enabled": settings.ALERT_EMAIL_ENABLED,
        "smtp_host": settings.SMTP_HOST,
        "smtp_port": settings.SMTP_PORT,
        "smtp_username": settings.SMTP_USERNAME,
        "from_email": settings.SMTP_FROM_EMAIL,
        "from_name": settings.SMTP_FROM_NAME,
        "recipients": settings.ALERT_EMAIL_RECIPIENTS,
        "critical_only": settings.ALERT_EMAIL_CRITICAL_ONLY,
        "cooldown_minutes": settings.ALERT_EMAIL_COOLDOWN_MINUTES
    }

@router.post("/alert/test", dependencies=[Depends(require_roles("admin", "operator"))])
async def test_alert_notification(request: AlertTestRequest):
    """Teste l'envoi d'une alerte"""
    manager = AlertManager()
    
    alert = {
        "severity": request.severity,
        "message": request.message,
        "device_ip": request.device_ip,
        "device_name": request.device_name,
        "timestamp": datetime.now().isoformat(),
        "network": settings.NETWORK_CIDR,
        "details": "Ceci est un test d'alerte"
    }
    
    result = await manager.process_alert(alert)
    
    return {
        "status": "success" if result.get("notified") else "not_notified",
        "result": result
    }

@router.get("/stats")
async def get_notification_stats():
    """Récupère les statistiques de notification"""
    manager = AlertManager()
    return manager.get_alert_stats()

@router.post("/cooldown/clear", dependencies=[Depends(require_roles("admin", "operator"))])
async def clear_cooldown(device_ip: Optional[str] = None):
    """Efface le cooldown des notifications"""
    manager = AlertManager()
    manager.clear_cooldown(device_ip)
    return {
        "status": "success",
        "message": f"Cooldown effacé pour {device_ip or 'tous les appareils'}"
    }