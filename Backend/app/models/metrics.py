from sqlalchemy import Column, String, Integer, Float, DateTime, JSON, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from .base import BaseModel
import uuid

class MetricHistory(BaseModel):
    """Historique des métriques réseau"""
    __tablename__ = "metric_history"
    
    device_ip = Column(String(45), nullable=False, index=True)
    device_hostname = Column(String(255))
    timestamp = Column(DateTime, nullable=False, index=True)
    
    # Métriques de performance
    rtt_avg = Column(Float)  # Latence moyenne (ms)
    rtt_min = Column(Float)  # Latence min (ms)
    rtt_max = Column(Float)  # Latence max (ms)
    packet_loss = Column(Float)  # % de perte de paquets
    
    # Statut
    status = Column(String(20))  # online, offline, degraded
    
    # Informations supplémentaires - RENOMMÉ DE "metadata" VERS "extra_info"
    extra_info = Column(JSON)  # Métriques additionnelles
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "device_ip": self.device_ip,
            "device_hostname": self.device_hostname,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "rtt_avg": self.rtt_avg,
            "rtt_min": self.rtt_min,
            "rtt_max": self.rtt_max,
            "packet_loss": self.packet_loss,
            "status": self.status,
            "extra_info": self.extra_info
        }

class AlertHistory(BaseModel):
    """Historique des alertes"""
    __tablename__ = "alert_history"
    
    device_ip = Column(String(45), nullable=False, index=True)
    device_hostname = Column(String(255))
    severity = Column(String(20))  # critical, warning, info
    message = Column(String(500))
    details = Column(JSON)
    resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime)
    resolved_by = Column(String(100))
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "device_ip": self.device_ip,
            "device_hostname": self.device_hostname,
            "severity": self.severity,
            "message": self.message,
            "details": self.details,
            "resolved": self.resolved,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
            "resolved_by": self.resolved_by,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }

class DeviceHistory(BaseModel):
    """Historique des appareils"""
    __tablename__ = "device_history"
    
    device_ip = Column(String(45), nullable=False, unique=True, index=True)
    device_hostname = Column(String(255))
    device_type = Column(String(50))
    vendor = Column(String(100))
    mac = Column(String(17))
    os = Column(String(100))
    first_seen = Column(DateTime)
    last_seen = Column(DateTime)
    status = Column(String(20))
    open_ports = Column(JSON)
    extra_metadata = Column(JSON)  # RENOMMÉ DE "metadata" VERS "extra_metadata"
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "device_ip": self.device_ip,
            "device_hostname": self.device_hostname,
            "device_type": self.device_type,
            "vendor": self.vendor,
            "mac": self.mac,
            "os": self.os,
            "first_seen": self.first_seen.isoformat() if self.first_seen else None,
            "last_seen": self.last_seen.isoformat() if self.last_seen else None,
            "status": self.status,
            "open_ports": self.open_ports,
            "extra_metadata": self.extra_metadata
        }