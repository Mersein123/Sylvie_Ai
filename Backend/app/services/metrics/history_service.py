from sqlalchemy.orm import Session
from sqlalchemy import desc, and_
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import logging
from app.models.metrics import MetricHistory, AlertHistory, DeviceHistory
from app.core.database import SessionLocal

logger = logging.getLogger(__name__)

class HistoryService:
    """Service de gestion de l'historique des métriques"""
    
    def __init__(self):
        self.db = SessionLocal()
    
    def close(self):
        """Ferme la connexion à la base de données"""
        self.db.close()
    
    # ============================================================
    # MÉTRIQUES
    # ============================================================
    
    def save_metric(self, metric_data: Dict[str, Any]) -> MetricHistory:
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
                extra_info=metric_data.get("details", {})  # RENOMMÉ de "details" à "extra_info"
            )
            self.db.add(metric)
            self.db.commit()
            self.db.refresh(metric)
            logger.debug(f"✅ Métrique sauvegardée pour {metric.device_ip}")
            return metric
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ Erreur sauvegarde métrique: {e}")
            raise
    
    def save_metrics_batch(self, metrics: List[Dict[str, Any]]) -> List[MetricHistory]:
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
                    extra_info=metric_data.get("details", {})  # RENOMMÉ
                )
                self.db.add(metric)
                saved.append(metric)
            self.db.commit()
            logger.info(f"✅ {len(saved)} métriques sauvegardées")
            return saved
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ Erreur sauvegarde batch: {e}")
            raise
    
    def get_metrics(
        self,
        device_ip: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[MetricHistory]:
        """Récupère l'historique des métriques"""
        try:
            query = self.db.query(MetricHistory)
            
            if device_ip:
                query = query.filter(MetricHistory.device_ip == device_ip)
            
            if start_time:
                query = query.filter(MetricHistory.timestamp >= start_time)
            
            if end_time:
                query = query.filter(MetricHistory.timestamp <= end_time)
            
            return query.order_by(desc(MetricHistory.timestamp)).offset(offset).limit(limit).all()
        except Exception as e:
            logger.error(f"❌ Erreur récupération métriques: {e}")
            return []
    
    def get_metrics_aggregated(
        self,
        device_ip: str,
        period: str = "hour",
        hours: int = 24
    ) -> List[Dict]:
        """
        Récupère les métriques agrégées par période
        
        period: "minute", "hour", "day"
        """
        try:
            from sqlalchemy import func
            
            if period == "minute":
                interval = "1 minute"
            elif period == "hour":
                interval = "1 hour"
            else:
                interval = "1 day"
            
            # Requête d'agrégation
            results = self.db.query(
                func.date_trunc(period, MetricHistory.timestamp).label("time"),
                func.avg(MetricHistory.rtt_avg).label("rtt_avg"),
                func.min(MetricHistory.rtt_min).label("rtt_min"),
                func.max(MetricHistory.rtt_max).label("rtt_max"),
                func.avg(MetricHistory.packet_loss).label("packet_loss_avg")
            ).filter(
                MetricHistory.device_ip == device_ip,
                MetricHistory.timestamp >= datetime.now() - timedelta(hours=hours)
            ).group_by("time").order_by("time").all()
            
            return [
                {
                    "timestamp": r.time.isoformat() if r.time else None,
                    "rtt_avg": float(r.rtt_avg) if r.rtt_avg else None,
                    "rtt_min": float(r.rtt_min) if r.rtt_min else None,
                    "rtt_max": float(r.rtt_max) if r.rtt_max else None,
                    "packet_loss_avg": float(r.packet_loss_avg) if r.packet_loss_avg else None
                }
                for r in results
            ]
        except Exception as e:
            logger.error(f"❌ Erreur agrégation métriques: {e}")
            return []
    
    # ============================================================
    # ALERTES
    # ============================================================
    
    def save_alert(self, alert_data: Dict[str, Any]) -> AlertHistory:
        """Sauvegarde une alerte"""
        try:
            alert = AlertHistory(
                device_ip=alert_data.get("device_ip"),
                device_hostname=alert_data.get("device_hostname"),
                severity=alert_data.get("severity", "info"),
                message=alert_data.get("message"),
                details=alert_data.get("details", {}),
                resolved=alert_data.get("resolved", False),
                resolved_at=alert_data.get("resolved_at"),
                resolved_by=alert_data.get("resolved_by")
            )
            self.db.add(alert)
            self.db.commit()
            self.db.refresh(alert)
            logger.info(f"🔔 Alerte sauvegardée: {alert.message}")
            return alert
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ Erreur sauvegarde alerte: {e}")
            raise
    
    def get_alerts(
        self,
        device_ip: Optional[str] = None,
        severity: Optional[str] = None,
        resolved: Optional[bool] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[AlertHistory]:
        """Récupère les alertes avec filtres"""
        try:
            query = self.db.query(AlertHistory)
            
            if device_ip:
                query = query.filter(AlertHistory.device_ip == device_ip)
            
            if severity:
                query = query.filter(AlertHistory.severity == severity)
            
            if resolved is not None:
                query = query.filter(AlertHistory.resolved == resolved)
            
            return query.order_by(desc(AlertHistory.created_at)).offset(offset).limit(limit).all()
        except Exception as e:
            logger.error(f"❌ Erreur récupération alertes: {e}")
            return []
    
    def resolve_alert(self, alert_id: str, resolved_by: str = "admin") -> Optional[AlertHistory]:
        """Marque une alerte comme résolue"""
        try:
            alert = self.db.query(AlertHistory).filter(AlertHistory.id == alert_id).first()
            if alert:
                alert.resolved = True
                alert.resolved_at = datetime.now()
                alert.resolved_by = resolved_by
                self.db.commit()
                self.db.refresh(alert)
                logger.info(f"✅ Alerte {alert_id} résolue par {resolved_by}")
                return alert
            return None
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ Erreur résolution alerte: {e}")
            raise
    
    # ============================================================
    # APPAREILS
    # ============================================================
    
    def save_device(self, device_data: Dict[str, Any]) -> DeviceHistory:
        """Sauvegarde ou met à jour un appareil"""
        try:
            device = self.db.query(DeviceHistory).filter(
                DeviceHistory.device_ip == device_data.get("device_ip")
            ).first()
            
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
                device.extra_metadata = device_data.get("extra_metadata", device.extra_metadata)  # RENOMMÉ
                self.db.commit()
                self.db.refresh(device)
                logger.debug(f"✅ Appareil {device.device_ip} mis à jour")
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
                    extra_metadata=device_data.get("extra_metadata", {})  # RENOMMÉ
                )
                self.db.add(device)
                self.db.commit()
                self.db.refresh(device)
                logger.info(f"✅ Nouvel appareil enregistré: {device.device_ip}")
            
            return device
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ Erreur sauvegarde appareil: {e}")
            raise
    
    # ============================================================
    # STATISTIQUES
    # ============================================================
    
    def get_stats(
        self,
        device_ip: Optional[str] = None,
        hours: int = 24
    ) -> Dict[str, Any]:
        """Récupère les statistiques des métriques"""
        try:
            start_time = datetime.now() - timedelta(hours=hours)
            query = self.db.query(MetricHistory).filter(
                MetricHistory.timestamp >= start_time
            )
            
            if device_ip:
                query = query.filter(MetricHistory.device_ip == device_ip)
            
            metrics = query.all()
            
            if not metrics:
                return {
                    "count": 0,
                    "avg_rtt": None,
                    "max_rtt": None,
                    "min_rtt": None,
                    "avg_packet_loss": None,
                    "uptime": None,
                    "downtime": None
                }
            
            # Calculer les statistiques
            rtts = [m.rtt_avg for m in metrics if m.rtt_avg is not None]
            packet_losses = [m.packet_loss for m in metrics if m.packet_loss is not None]
            
            # Uptime/downtime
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
                "downtime": (offline / total * 100) if total > 0 else 0,
                "total_checks": total,
                "online_checks": online,
                "offline_checks": offline
            }
        except Exception as e:
            logger.error(f"❌ Erreur récupération stats: {e}")
            return {}
    
    def cleanup_old_data(self, days: int = 30):
        """Supprime les données anciennes"""
        try:
            cutoff = datetime.now() - timedelta(days=days)
            
            # Supprimer les métriques
            deleted_metrics = self.db.query(MetricHistory).filter(
                MetricHistory.timestamp < cutoff
            ).delete()
            
            # Supprimer les alertes résolues anciennes
            deleted_alerts = self.db.query(AlertHistory).filter(
                AlertHistory.resolved == True,
                AlertHistory.resolved_at < cutoff
            ).delete()
            
            self.db.commit()
            logger.info(f"🧹 Nettoyage: {deleted_metrics} métriques, {deleted_alerts} alertes supprimées")
            return {"metrics": deleted_metrics, "alerts": deleted_alerts}
        except Exception as e:
            self.db.rollback()
            logger.error(f"❌ Erreur nettoyage: {e}")
            raise