"""
Service d'envoi d'emails pour les alertes
"""
import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formataddr
from typing import List, Optional, Dict, Any
from datetime import datetime
from jinja2 import Template
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

# ═══════════════════════════════════════════════════════════
# TEMPLATES HTML
# ═══════════════════════════════════════════════════════════

ALERT_EMAIL_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <style>
        body { font-family: 'Inter', Arial, sans-serif; background: #1A1A1A; color: #FFFFFF; margin: 0; padding: 20px; }
        .container { max-width: 600px; margin: 0 auto; background: #2D2D2D; border-radius: 12px; overflow: hidden; }
        .header { background: linear-gradient(135deg, #FF6B00, #FF8C00); padding: 20px; text-align: center; }
        .header h1 { margin: 0; color: #FFFFFF; font-size: 24px; }
        .header p { margin: 5px 0 0; color: rgba(255,255,255,0.9); font-size: 14px; }
        .content { padding: 30px; }
        .alert-box { padding: 20px; border-radius: 8px; margin-bottom: 20px; }
        .alert-critical { background: rgba(239, 68, 68, 0.1); border-left: 4px solid #EF4444; }
        .alert-warning { background: rgba(245, 158, 11, 0.1); border-left: 4px solid #F59E0B; }
        .alert-info { background: rgba(59, 130, 246, 0.1); border-left: 4px solid #3B82F6; }
        .alert-title { font-size: 18px; font-weight: 600; margin-bottom: 10px; }
        .alert-critical .alert-title { color: #EF4444; }
        .alert-warning .alert-title { color: #F59E0B; }
        .alert-info .alert-title { color: #3B82F6; }
        .alert-message { color: #FFFFFF; font-size: 16px; line-height: 1.5; margin-bottom: 15px; }
        .info-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 15px; }
        .info-item { background: rgba(0,0,0,0.2); padding: 10px; border-radius: 6px; }
        .info-label { color: #B3B3B3; font-size: 12px; text-transform: uppercase; }
        .info-value { color: #FFFFFF; font-size: 14px; font-weight: 500; margin-top: 3px; }
        .severity-badge { display: inline-block; padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 600; }
        .severity-critical { background: #EF4444; color: #FFFFFF; }
        .severity-warning { background: #F59E0B; color: #1A1A1A; }
        .severity-info { background: #3B82F6; color: #FFFFFF; }
        .footer { padding: 20px; text-align: center; color: #B3B3B3; font-size: 12px; border-top: 1px solid #3D3D3D; }
        .btn { display: inline-block; padding: 10px 20px; background: #FF6B00; color: #FFFFFF; text-decoration: none; border-radius: 8px; font-weight: 600; margin-top: 15px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔔 Alerte Réseau</h1>
            <p>Network AI Assistant</p>
        </div>
        <div class="content">
            <div class="alert-box alert-{{ alert.severity }}">
                <div class="alert-title">
                    <span class="severity-badge severity-{{ alert.severity }}">
                        {{ alert.severity|upper }}
                    </span>
                </div>
                <div class="alert-message">{{ alert.message }}</div>
                
                <div class="info-grid">
                    <div class="info-item">
                        <div class="info-label">Appareil</div>
                        <div class="info-value">{{ alert.device_name or 'Inconnu' }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">IP</div>
                        <div class="info-value">{{ alert.device_ip or 'N/A' }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Date</div>
                        <div class="info-value">{{ alert.timestamp }}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Réseau</div>
                        <div class="info-value">{{ alert.network or 'N/A' }}</div>
                    </div>
                </div>
                
                {% if alert.details %}
                <div class="info-item" style="margin-top: 10px;">
                    <div class="info-label">Détails</div>
                    <div class="info-value">{{ alert.details }}</div>
                </div>
                {% endif %}
            </div>
            
            <div style="text-align: center;">
                <a href="{{ dashboard_url }}/alerts" class="btn">Voir dans le dashboard</a>
            </div>
        </div>
        <div class="footer">
            <p>Cet email a été envoyé automatiquement par Network AI Assistant</p>
            <p>© {{ year }} Network AI - Tous droits réservés</p>
        </div>
    </div>
</body>
</html>
"""

# ═══════════════════════════════════════════════════════════
# SERVICE EMAIL
# ═══════════════════════════════════════════════════════════

class EmailService:
    """Service d'envoi d'emails"""
    
    def __init__(self):
        self.host = settings.SMTP_HOST
        self.port = settings.SMTP_PORT
        self.username = settings.SMTP_USERNAME
        self.password = settings.SMTP_PASSWORD
        self.use_tls = settings.SMTP_USE_TLS
        self.from_email = settings.SMTP_FROM_EMAIL
        self.from_name = settings.SMTP_FROM_NAME
        self.enabled = settings.ALERT_EMAIL_ENABLED
    
    async def send_email(
        self,
        to: List[str],
        subject: str,
        html_content: str,
        text_content: Optional[str] = None
    ) -> bool:
        """Envoie un email"""
        if not self.enabled:
            logger.warning("⚠️ Notifications email désactivées")
            return False
        
        if not self.username or not self.password:
            logger.error("❌ Credentials SMTP non configurés")
            return False
        
        try:
            # Créer le message
            message = MIMEMultipart("alternative")
            message["From"] = formataddr((self.from_name, self.from_email))
            message["To"] = ", ".join(to)
            message["Subject"] = subject
            
            # Ajouter le texte brut
            if text_content:
                message.attach(MIMEText(text_content, "plain", "utf-8"))
            
            # Ajouter le HTML
            message.attach(MIMEText(html_content, "html", "utf-8"))
            
            # Envoyer
            await aiosmtplib.send(
                message,
                hostname=self.host,
                port=self.port,
                username=self.username,
                password=self.password,
                use_tls=self.use_tls,
                start_tls=not self.use_tls and self.port == 587
            )
            
            logger.info(f"✅ Email envoyé à {to}: {subject}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur envoi email: {e}")
            return False
    
    async def send_alert_email(self, alert: Dict[str, Any], recipients: List[str] = None) -> bool:
        """Envoie un email d'alerte"""
        try:
            # Déterminer les destinataires
            to = recipients or settings.ALERT_EMAIL_RECIPIENTS
            if not to:
                logger.warning("⚠️ Aucun destinataire configuré")
                return False
            
            # Filtrer par sévérité
            if settings.ALERT_EMAIL_CRITICAL_ONLY and alert.get("severity") != "critical":
                logger.debug(f"⏭️ Alerte ignorée (non critique): {alert.get('severity')}")
                return False
            
            # Préparer le contexte
            context = {
                "alert": alert,
                "dashboard_url": "http://localhost:3000",
                "year": datetime.now().year
            }
            
            # Rendre le template
            template = Template(ALERT_EMAIL_TEMPLATE)
            html_content = template.render(**context)
            
            # Sujet
            severity_emoji = {
                "critical": "🚨",
                "warning": "⚠️",
                "info": "ℹ️"
            }
            emoji = severity_emoji.get(alert.get("severity", "info"), "🔔")
            subject = f"{emoji} [{alert.get('severity', 'ALERT').upper()}] {alert.get('message', 'Alerte réseau')}"
            
            # Texte brut
            text_content = f"""
Network AI Assistant - Alerte

Sévérité: {alert.get('severity', 'unknown').upper()}
Appareil: {alert.get('device_name', 'Inconnu')}
IP: {alert.get('device_ip', 'N/A')}
Message: {alert.get('message', '')}
Date: {alert.get('timestamp', datetime.now().isoformat())}

Voir le dashboard: http://localhost:3000/alerts
"""
            
            # Envoyer
            return await self.send_email(to, subject, html_content, text_content)
            
        except Exception as e:
            logger.error(f"❌ Erreur envoi alerte email: {e}")
            return False
    
    async def send_test_email(self, to: str) -> bool:
        """Envoie un email de test"""
        test_alert = {
            "severity": "critical",
            "message": "Ceci est un email de test pour vérifier la configuration SMTP",
            "device_name": "test-device",
            "device_ip": "192.168.1.100",
            "timestamp": datetime.now().isoformat(),
            "details": "Si vous recevez cet email, la configuration SMTP est correcte !",
            "network": "192.168.1.0/24"
        }
        
        return await self.send_alert_email(test_alert, [to])