from sqlalchemy import Column, String, Integer, DateTime, JSON, Boolean, Text
from sqlalchemy.orm import validates
from .base import BaseModel
from app.core.credentials import encrypt_secret

class NetworkConfig(BaseModel):
    """Configuration réseau de l'admin"""
    __tablename__ = "network_config"
    
    # Informations principales
    name = Column(String(255), nullable=False, default="Réseau principal")
    network_cidr = Column(String(50), nullable=False)  # 192.168.1.0/24
    gateway = Column(String(45))  # 192.168.1.1
    dns_servers = Column(JSON, default=list)  # ["8.8.8.8", "1.1.1.1"]
    vlan_id = Column(Integer, nullable=True)
    
    # Credentials
    ssh_username = Column(String(100), nullable=True)
    ssh_password = Column(Text, nullable=True)
    ssh_port = Column(Integer, default=22)
    
    snmp_community = Column(Text, nullable=True)
    snmp_version = Column(String(10), default="2c")
    
    telnet_username = Column(String(100), nullable=True)
    telnet_password = Column(Text, nullable=True)
    telnet_port = Column(Integer, default=23)
    
    # Options de scan
    scan_interval = Column(Integer, default=30)  # secondes
    deep_scan = Column(Boolean, default=False)
    auto_discovery = Column(Boolean, default=True)
    auto_monitoring = Column(Boolean, default=True)
    
    # Plages d'IPs à ignorer
    ignore_ips = Column(JSON, default=list)  # ["192.168.1.254"]
    exclude_ranges = Column(JSON, default=list)  # ["192.168.1.200-192.168.1.250"]
    
    # Statut
    is_active = Column(Boolean, default=True)
    last_scan = Column(DateTime, nullable=True)
    devices_count = Column(Integer, default=0)
    
    # Informations LLM
    llm_enabled = Column(Boolean, default=True)
    llm_context = Column(Text, nullable=True)  # Contexte additionnel pour le LLM

    @validates("ssh_password", "telnet_password", "snmp_community")
    def encrypt_credentials(self, key, value):
        return encrypt_secret(value)
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "name": self.name,
            "network_cidr": self.network_cidr,
            "gateway": self.gateway,
            "dns_servers": self.dns_servers,
            "vlan_id": self.vlan_id,
            "ssh_username": self.ssh_username,
            "ssh_port": self.ssh_port,
            "snmp_community_set": bool(self.snmp_community),
            "snmp_version": self.snmp_version,
            "telnet_username": self.telnet_username,
            "telnet_port": self.telnet_port,
            "scan_interval": self.scan_interval,
            "deep_scan": self.deep_scan,
            "auto_discovery": self.auto_discovery,
            "auto_monitoring": self.auto_monitoring,
            "ignore_ips": self.ignore_ips,
            "exclude_ranges": self.exclude_ranges,
            "is_active": self.is_active,
            "last_scan": self.last_scan.isoformat() if self.last_scan else None,
            "devices_count": self.devices_count,
            "llm_enabled": self.llm_enabled,
            "llm_context": self.llm_context,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }