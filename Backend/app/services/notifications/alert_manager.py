"""
Gestionnaire d'alertes avec notifications
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict
import logging

from app.services.notifications.email_service import EmailService
from app.core.config import settings

logger = logging.getLogger(__name__)

class AlertManager:
    """Gestionnaire d'alertes avec anti-spam et notifications"""
    
    def __init__(self):
        self.email_service = EmailService()
        self.alert_history = defaultdict(list)  # {device_ip: [alerts]}
        self.last_notification = {}  # {alert_key: datetime}
        self.cooldown_minutes = settings.ALERT_EMAIL_COOLDOWN_MINUTES
    
    def _get_alert_key(self, alert: Dict) -> str:
        """Génère une clé unique pour l'alerte"""
        return f"{alert.get('device_ip')}:{alert.get('severity')}:{alert.get('message', '')[:50]}"
    
    def _should_notify(self, alert: Dict) -> bool:
        """Vérifie si l'alerte doit être notifiée (anti-spam)"""
        key = self._get_alert_key(alert)
        now = datetime.now()
        
        # Vérifier le cooldown
        if key in self.last_notification:
            last = self.last_notification[key]
            if now - last < timedelta(minutes=self.cooldown_minutes):
                logger.debug(f"⏭️ Alerte en cooldown: {key}")
                return False
        
        return True
    
    async def process_alert(self, alert: Dict[str, Any]) -> Dict[str, Any]:
        """
        Traite une alerte:
        1. Vérifie si notification nécessaire
        2. Envoie les notifications
        3. Enregistre dans l'historique
        """
        result = {
            "alert": alert,
            "notified": False,
            "channels": []
        }
        
        try:
            # Ajouter le timestamp si manquant
            if "timestamp" not in alert:
                alert["timestamp"] = datetime.now().isoformat()
            
            # Ajouter le réseau
            if "network" not in alert:
                alert["network"] = settings.NETWORK_CIDR
            
            # Vérifier si notification nécessaire
            if not self._should_notify(alert):
                result["skipped"] = "cooldown"
                return result
            
            # Envoyer email si critique
            if alert.get("severity") == "critical":
                email_sent = await self.email_service.send_alert_email(alert)
                if email_sent:
                    result["notified"] = True
                    result["channels"].append("email")
                    
                    # Mettre à jour le cooldown
                    key = self._get_alert_key(alert)
                    self.last_notification[key] = datetime.now()
            
            # Enregistrer dans l'historique
            device_ip = alert.get("device_ip", "unknown")
            self.alert_history[device_ip].append({
                **alert,
                "notified": result["notified"],
                "channels": result["channels"]
            })
            
            # Limiter l'historique
            if len(self.alert_history[device_ip]) > 100:
                self.alert_history[device_ip] = self.alert_history[device_ip][-50:]
            
            logger.info(f"📧 Alerte traitée: {alert.get('message')} (notifiée: {result['notified']})")
            
        except Exception as e:
            logger.error(f"❌ Erreur traitement alerte: {e}")
            result["error"] = str(e)
        
        return result
    
    async def process_alerts_batch(self, alerts: List[Dict[str, Any]]) -> List[Dict]:
        """Traite un lot d'alertes"""
        results = []
        for alert in alerts:
            result = await self.process_alert(alert)
            results.append(result)
        return results
    
    def get_alert_stats(self) -> Dict[str, Any]:
        """Récupère les statistiques des alertes"""
        total = sum(len(alerts) for alerts in self.alert_history.values())
        
        by_severity = defaultdict(int)
        by_device = defaultdict(int)
        
        for device_ip, alerts in self.alert_history.items():
            for alert in alerts:
                by_severity[alert.get("severity", "unknown")] += 1
                by_device[device_ip] += 1
        
        return {
            "total_alerts": total,
            "by_severity": dict(by_severity),
            "by_device": dict(by_device),
            "devices_with_alerts": len(self.alert_history),
            "last_notification": max(self.last_notification.values()).isoformat() if self.last_notification else None
        }
    
    def clear_cooldown(self, device_ip: str = None):
        """Efface le cooldown (pour tests)"""
        if device_ip:
            keys_to_remove = [k for k in self.last_notification if k.startswith(device_ip)]
            for k in keys_to_remove:
                del self.last_notification[k]
        else:
            self.last_notification.clear()