from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
import ipaddress

class NetworkConfigCreate(BaseModel):
    """Schéma pour créer une configuration réseau"""
    name: str = Field(default="Réseau principal", description="Nom du réseau")
    network_cidr: str = Field(..., description="Réseau CIDR (ex: 192.168.1.0/24)")
    gateway: Optional[str] = Field(None, description="Passerelle (ex: 192.168.1.1)")
    dns_servers: List[str] = Field(default=[], description="Serveurs DNS")
    
    # Credentials (optionnel)
    ssh_username: Optional[str] = None
    ssh_password: Optional[str] = None
    ssh_port: int = 22
    
    snmp_community: Optional[str] = None
    snmp_version: str = "2c"
    
    telnet_username: Optional[str] = None
    telnet_password: Optional[str] = None
    telnet_port: int = 23
    
    # Options
    scan_interval: int = Field(default=30, ge=5, le=3600)
    deep_scan: bool = False
    auto_discovery: bool = True
    auto_monitoring: bool = True
    
    ignore_ips: List[str] = []
    exclude_ranges: List[str] = []
    
    llm_enabled: bool = True
    llm_context: Optional[str] = None
    
    @validator('network_cidr')
    def validate_network_cidr(cls, v):
        """Valide le format CIDR"""
        try:
            ipaddress.ip_network(v, strict=False)
        except ValueError:
            raise ValueError(f"Format CIDR invalide: {v}")
        return v
    
    @validator('gateway')
    def validate_gateway(cls, v):
        """Valide l'adresse IP de la passerelle"""
        if v:
            try:
                ipaddress.ip_address(v)
            except ValueError:
                raise ValueError(f"Adresse IP invalide: {v}")
        return v
    
    @validator('dns_servers')
    def validate_dns_servers(cls, v):
        """Valide les serveurs DNS"""
        for dns in v:
            try:
                ipaddress.ip_address(dns)
            except ValueError:
                raise ValueError(f"Adresse DNS invalide: {dns}")
        return v

class NetworkConfigUpdate(BaseModel):
    """Schéma pour mettre à jour une configuration"""
    name: Optional[str] = None
    network_cidr: Optional[str] = None
    gateway: Optional[str] = None
    dns_servers: Optional[List[str]] = None
    
    ssh_username: Optional[str] = None
    ssh_password: Optional[str] = None
    ssh_port: Optional[int] = None
    
    snmp_community: Optional[str] = None
    snmp_version: Optional[str] = None
    
    telnet_username: Optional[str] = None
    telnet_password: Optional[str] = None
    telnet_port: Optional[int] = None
    
    scan_interval: Optional[int] = None
    deep_scan: Optional[bool] = None
    auto_discovery: Optional[bool] = None
    auto_monitoring: Optional[bool] = None
    
    ignore_ips: Optional[List[str]] = None
    exclude_ranges: Optional[List[str]] = None
    
    llm_enabled: Optional[bool] = None
    llm_context: Optional[str] = None

class NetworkConfigResponse(BaseModel):
    """Schéma de réponse"""
    id: str
    name: str
    network_cidr: str
    gateway: Optional[str]
    dns_servers: List[str]
    ssh_username: Optional[str]
    ssh_port: int
    snmp_community_set: bool
    snmp_version: str
    telnet_username: Optional[str]
    telnet_port: int
    scan_interval: int
    deep_scan: bool
    auto_discovery: bool
    auto_monitoring: bool
    ignore_ips: List[str]
    exclude_ranges: List[str]
    is_active: bool
    last_scan: Optional[str]
    devices_count: int
    llm_enabled: bool
    llm_context: Optional[str]
    created_at: Optional[str]
    updated_at: Optional[str]
    
    class Config:
        from_attributes = True

class NetworkConfigTest(BaseModel):
    """Schéma pour tester la connexion"""
    network_cidr: str
    gateway: Optional[str] = None