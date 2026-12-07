import httpx
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.core.config import settings

class AlertNotifier:
    """Envoie des notifications pour les alertes"""
    
    async def send_webhook(self, alert: dict):
        """Envoie une alerte via webhook"""
        if settings.NOTIFICATION_WEBHOOK_URL:
            async with httpx.AsyncClient() as client:
                await client.post(
                    settings.NOTIFICATION_WEBHOOK_URL,
                    json=alert
                )
    
    async def send_slack(self, alert: dict):
        """Envoie une alerte via Slack"""
        if settings.NOTIFICATION_SLACK:
            severity_emoji = {
                "critical": "🚨",
                "warning": "⚠️",
                "info": "ℹ️"
            }
            message = {
                "text": f"{severity_emoji.get(alert['severity'], '📢')} *{alert['severity'].upper()}*: {alert['message']}"
            }
            async with httpx.AsyncClient() as client:
                await client.post(
                    settings.NOTIFICATION_SLACK,
                    json=message
                )
    
    async def send_email(self, alert: dict):
        """Envoie une alerte par email"""
        if settings.NOTIFICATION_EMAIL:
            # Configuration SMTP à ajouter
            pass