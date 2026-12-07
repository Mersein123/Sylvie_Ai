from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import logging

from app.models.metrics import MetricHistory, AlertHistory, DeviceHistory
from app.core.database import AsyncSessionLocal

logger = logging.getLogger(__name__)

class AsyncHistoryService:
    """Service asynchrone de gestion de l'historique"""
    
    def __init__(self):
        self.db: Optional[AsyncSession] = None
    
    async def __aenter__(self):
        self.db = AsyncSessionLocal()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.db:
            await self.db.close()
    
    # ============================================================
    # MÉTRIQUES
    # ============================================================
    
    async def save_metric(self, metric_data: Dict[str, Any]) -> MetricHistory:
        """Sauvegarde une métrique"""
        try:
            metric = MetricHistory(
                device_ip=metric_data.get("device_ip"),
                device_hostname=metric_data.get("device_hostname"),
                timestamp=metric_data.get("timestamp", datetime.now()),
                rtt_avg=metric_data.get("rtt_avg"),
                rtt_min=metric_data.get("rtt_min"),
                rtt_max=metric_data.get("rtt_max"),
                packet_loss=metric_data.get("packet_loss"),
                status=metric_data.get("status"),
                extra_info=metric_data.get("extra_info", {})
            )
            self.db.add(metric)
            await self.db.commit()
            await self.db.refresh(metric)
            return metric
        except Exception as e:
            await self.db.rollback()
            logger.error(f"❌ Erreur sauvegarde métrique: {e}")
            raise
    
    async def save_metrics_batch(self, metrics: List[Dict[str, Any]]) -> List[MetricHistory]:
        """Sauvegarde un lot de métriques"""
        try:
            saved = []
            for metric_data in metrics:
                metric = MetricHistory(
                    device_ip=metric_data.get("device_ip"),
                    device_hostname=metric_data.get("device_hostname"),
                    timestamp=metric_data.get("timestamp", datetime.now()),
                    rtt_avg=metric_data.get("rtt_avg"),
                    rtt_min=metric_data.get("rtt_min"),
                    rtt_max=metric_data.get("rtt_max"),
                    packet_loss=metric_data.get("packet_loss"),
                    status=metric_data.get("status"),
                    extra_info=metric_data.get("extra_info", {})
                )
                self.db.add(metric)
                saved.append(metric)
            await self.db.commit()
            logger.info(f"✅ {len(saved)} métriques sauvegardées")
            return saved
        except Exception as e:
            await self.db.rollback()
            logger.error(f"❌ Erreur sauvegarde batch: {e}")
            raise
    
    async def get_metrics(
        self,
        device_ip: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[MetricHistory]:
        """Récupère l'historique des métriques"""
        try:
            query = select(MetricHistory)
            
            if device_ip:
                query = query.where(MetricHistory.device_ip == device_ip)
            
            if start_time:
                query = query.where(MetricHistory.timestamp >= start_time)
            
            if end_time:
                query = query.where(MetricHistory.timestamp <= end_time)
            
            query = query.order_by(desc(MetricHistory.timestamp)).offset(offset).limit(limit)
            
            result = await self.db.execute(query)
            return result.scalars().all()
        except Exception as e:
            logger.error(f"❌ Erreur récupération métriques: {e}")
            return []
    
    # ============================================================
    # ALERTES
    # ============================================================
    
    async def save_alert(self, alert_data: Dict[str, Any]) -> AlertHistory:
        """Sauvegarde une alerte"""
        try:
            alert = AlertHistory(
                device_ip=alert_data.get("device_ip"),
                device_hostname=alert_data.get("device_hostname"),
                severity=alert_data.get("severity", "info"),
                message=alert_data.get("message"),
                details=alert_data.get("details", {}),
                resolved=alert_data.get("resolved", False)
            )
            self.db.add(alert)
            await self.db.commit()
            await self.db.refresh(alert)
            return alert
        except Exception as e:
            await self.db.rollback()
            logger.error(f"❌ Erreur sauvegarde alerte: {e}")
            raise
    
    async def get_alerts(
        self,
        device_ip: Optional[str] = None,
        severity: Optional[str] = None,
        resolved: Optional[bool] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[AlertHistory]:
        """Récupère les alertes avec filtres"""
        try:
            query = select(AlertHistory)
            
            if device_ip:
                query = query.where(AlertHistory.device_ip == device_ip)
            
            if severity:
                query = query.where(AlertHistory.severity == severity)
            
            if resolved is not None:
                query = query.where(AlertHistory.resolved == resolved)
            
            query = query.order_by(desc(AlertHistory.created_at)).offset(offset).limit(limit)
            
            result = await self.db.execute(query)
            return result.scalars().all()
        except Exception as e:
            logger.error(f"❌ Erreur récupération alertes: {e}")
            return []
    
    # ============================================================
    # APPAREILS
    # ============================================================
    
    async def save_device(self, device_data: Dict[str, Any]) -> DeviceHistory:
        """Sauvegarde ou met à jour un appareil"""
        try:
            # Chercher si existe
            query = select(DeviceHistory).where(
                DeviceHistory.device_ip == device_data.get("device_ip")
            )
            result = await self.db.execute(query)
            device = result.scalar_one_or_none()
            
            if device:
                # Mettre à jour
                device.device_hostname = device_data.get("device_hostname", device.device_hostname)
                device.device_type = device_data.get("device_type", device.device_type)
                device.vendor = device_data.get("vendor", device.vendor)
                device.mac = device_data.get("mac", device.mac)
                device.os = device_data.get("os", device.os)
                device.last_seen = datetime.now()
                device.status = device_data.get("status", device.status)
                device.open_ports = device_data.get("open_ports", device.open_ports)
                device.extra_metadata = device_data.get("extra_metadata", device.extra_metadata)
            else:
                # Créer
                device = DeviceHistory(
                    device_ip=device_data.get("device_ip"),
                    device_hostname=device_data.get("device_hostname"),
                    device_type=device_data.get("device_type"),
                    vendor=device_data.get("vendor"),
                    mac=device_data.get("mac"),
                    os=device_data.get("os"),
                    first_seen=datetime.now(),
                    last_seen=datetime.now(),
                    status=device_data.get("status", "unknown"),
                    open_ports=device_data.get("open_ports", []),
                    extra_metadata=device_data.get("extra_metadata", {})
                )
                self.db.add(device)
            
            await self.db.commit()
            await self.db.refresh(device)
            return device
        except Exception as e:
            await self.db.rollback()
            logger.error(f"❌ Erreur sauvegarde appareil: {e}")
            raise
    
    # ============================================================
    # STATISTIQUES
    # ============================================================
    
    async def get_stats(
        self,
        device_ip: Optional[str] = None,
        hours: int = 24
    ) -> Dict[str, Any]:
        """Récupère les statistiques"""
        try:
            start_time = datetime.now() - timedelta(hours=hours)
            query = select(MetricHistory).where(MetricHistory.timestamp >= start_time)
            
            if device_ip:
                query = query.where(MetricHistory.device_ip == device_ip)
            
            result = await self.db.execute(query)
            metrics = result.scalars().all()
            
            if not metrics:
                return {"count": 0}
            
            rtts = [m.rtt_avg for m in metrics if m.rtt_avg is not None]
            packet_losses = [m.packet_loss for m in metrics if m.packet_loss is not None]
            total = len(metrics)
            online = sum(1 for m in metrics if m.status == "online")
            offline = sum(1 for m in metrics if m.status == "offline")
            
            return {
                "count": len(metrics),
                "avg_rtt": sum(rtts) / len(rtts) if rtts else None,
                "max_rtt": max(rtts) if rtts else None,
                "min_rtt": min(rtts) if rtts else None,
                "avg_packet_loss": sum(packet_losses) / len(packet_losses) if packet_losses else None,
                "uptime": (online / total * 100) if total > 0 else 0,
                "downtime": (offline / total * 100) if total > 0 else 0
            }
        except Exception as e:
            logger.error(f"❌ Erreur stats: {e}")
            return {}