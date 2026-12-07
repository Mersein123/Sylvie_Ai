from sqlalchemy import Column, String, Integer, Float, DateTime, JSON, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID  # Pour PostgreSQL
from .base import BaseModel
import uuid

class Device(BaseModel):
    __tablename__ = "devices"
    
    hostname = Column(String(255), nullable=False, unique=True)
    ip_address = Column(String(45), nullable=False)
    device_type = Column(String(100))
    vendor = Column(String(100))
    model = Column(String(100))
    os_version = Column(String(100))
    location = Column(String(255))
    status = Column(String(50), default="unknown")
    last_seen = Column(DateTime)
    extra_metadata = Column(JSON)  # Renommé de "metadata" à "extra_metadata"
    
    # Relations
    interfaces = relationship("Interface", back_populates="device", cascade="all, delete-orphan")
    diagnostics = relationship("Diagnostic", back_populates="device")
    alerts = relationship("Alert", back_populates="device")

class Interface(BaseModel):
    __tablename__ = "interfaces"
    
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.id"), nullable=False)
    name = Column(String(100), nullable=False)
    description = Column(String(255))
    type = Column(String(50))
    mac_address = Column(String(17))
    ip_address = Column(String(45))
    subnet_mask = Column(String(15))
    speed = Column(Integer)
    status = Column(String(20), default="down")
    is_up = Column(Boolean, default=False)
    last_change = Column(DateTime)
    
    # Relations
    device = relationship("Device", back_populates="interfaces")
    metrics = relationship("InterfaceMetrics", back_populates="interface", cascade="all, delete-orphan")

class InterfaceMetrics(BaseModel):
    __tablename__ = "interface_metrics"
    
    interface_id = Column(UUID(as_uuid=True), ForeignKey("interfaces.id"), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    rx_bytes = Column(Float, default=0)
    tx_bytes = Column(Float, default=0)
    rx_packets = Column(Float, default=0)
    tx_packets = Column(Float, default=0)
    errors = Column(Integer, default=0)
    drops = Column(Integer, default=0)
    utilization = Column(Float, default=0.0)
    
    # Relations
    interface = relationship("Interface", back_populates="metrics")

class Topology(BaseModel):
    __tablename__ = "topologies"
    
    name = Column(String(255), nullable=False)
    description = Column(String(500))
    nodes = Column(JSON)
    edges = Column(JSON)
    discovered_at = Column(DateTime, nullable=False)
    is_active = Column(Boolean, default=True)

class Diagnostic(BaseModel):
    __tablename__ = "diagnostics"
    
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.id"), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    diagnostic_type = Column(String(100))
    command = Column(String(500))
    result = Column(JSON)
    success = Column(Boolean, default=False)
    error_message = Column(String(500))
    duration_ms = Column(Float)
    
    # Relations
    device = relationship("Device", back_populates="diagnostics")

class Alert(BaseModel):
    __tablename__ = "alerts"
    
    device_id = Column(UUID(as_uuid=True), ForeignKey("devices.id"), nullable=False)
    severity = Column(String(20), default="info")
    category = Column(String(100))
    message = Column(String(500))
    details = Column(JSON)
    is_resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime)
    resolved_by = Column(String(100))
    resolution_note = Column(String(500))
    
    # Relations
    device = relationship("Device", back_populates="alerts")