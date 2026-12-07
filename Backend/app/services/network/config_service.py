from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from typing import List, Optional, Dict, Any
from datetime import datetime
import asyncio
import logging

from app.models.network_config import NetworkConfig
from app.core.database import AsyncSessionLocal
from app.services.network.discovery import NetworkDiscovery
from app.services.network.monitor import NetworkMonitor
from app.services.network.topology import TopologyService
from app.core.network_scope import validate_authorized_cidr

logger = logging.getLogger(__name__)

class NetworkConfigService:
    """Service async de gestion de la configuration réseau"""
    
    def __init__(self):
        self.discovery = NetworkDiscovery()
        self.monitor = NetworkMonitor()
        self.topology = TopologyService()
    
    async def __aenter__(self):
        self.db = AsyncSessionLocal()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if hasattr(self, 'db'):
            await self.db.close()
    
    # ============================================================
    # CRUD
    # ============================================================
    
    async def create_config(self, config_data: Dict[str, Any]) -> NetworkConfig:
        """Crée une configuration réseau"""
        try:
            # Désactiver les anciennes
            query = select(NetworkConfig).where(NetworkConfig.is_active == True)
            result = await self.db.execute(query)
            existing = result.scalar_one_or_none()
            
            if existing:
                existing.is_active = False
            
            # Créer la nouvelle
            config = NetworkConfig(
                name=config_data.get("name", "Réseau principal"),
                network_cidr=config_data.get("network_cidr"),
                gateway=config_data.get("gateway"),
                dns_servers=config_data.get("dns_servers", []),
                ssh_username=config_data.get("ssh_username"),
                ssh_password=config_data.get("ssh_password"),
                ssh_port=config_data.get("ssh_port", 22),
                snmp_community=config_data.get("snmp_community"),
                snmp_version=config_data.get("snmp_version", "2c"),
                telnet_username=config_data.get("telnet_username"),
                telnet_password=config_data.get("telnet_password"),
                telnet_port=config_data.get("telnet_port", 23),
                scan_interval=config_data.get("scan_interval", 30),
                deep_scan=config_data.get("deep_scan", False),
                auto_discovery=config_data.get("auto_discovery", True),
                auto_monitoring=config_data.get("auto_monitoring", True),
                ignore_ips=config_data.get("ignore_ips", []),
                exclude_ranges=config_data.get("exclude_ranges", []),
                llm_enabled=config_data.get("llm_enabled", True),
                llm_context=config_data.get("llm_context"),
                is_active=True
            )
            
            self.db.add(config)
            await self.db.commit()
            await self.db.refresh(config)
            
            logger.info(f"✅ Configuration créée: {config.name}")
            return config
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"❌ Erreur création config: {e}")
            raise
    
    async def get_active_config(self) -> Optional[NetworkConfig]:
        """Récupère la configuration active"""
        query = select(NetworkConfig).where(NetworkConfig.is_active == True)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def get_all_configs(self) -> List[NetworkConfig]:
        """Récupère toutes les configurations"""
        query = select(NetworkConfig).order_by(desc(NetworkConfig.created_at))
        result = await self.db.execute(query)
        return result.scalars().all()
    
    async def get_config_by_id(self, config_id: str) -> Optional[NetworkConfig]:
        """Récupère une configuration par ID"""
        query = select(NetworkConfig).where(NetworkConfig.id == config_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def update_config(self, config_id: str, config_data: Dict[str, Any]) -> Optional[NetworkConfig]:
        """Met à jour une configuration"""
        try:
            config = await self.get_config_by_id(config_id)
            if not config:
                return None
            
            for field, value in config_data.items():
                if value is not None and hasattr(config, field):
                    setattr(config, field, value)
            
            config.updated_at = datetime.now()
            await self.db.commit()
            await self.db.refresh(config)
            
            logger.info(f"✅ Configuration mise à jour: {config.name}")
            return config
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"❌ Erreur mise à jour: {e}")
            raise
    
    async def delete_config(self, config_id: str) -> bool:
        """Supprime une configuration"""
        try:
            config = await self.get_config_by_id(config_id)
            if not config:
                return False
            
            await self.db.delete(config)
            await self.db.commit()
            logger.info(f"✅ Configuration supprimée: {config.name}")
            return True
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"❌ Erreur suppression: {e}")
            raise
    
    async def activate_config(self, config_id: str) -> Optional[NetworkConfig]:
        """Active une configuration"""
        try:
            # Désactiver toutes
            query = select(NetworkConfig)
            result = await self.db.execute(query)
            configs = result.scalars().all()
            
            for c in configs:
                c.is_active = False
            
            # Activer celle-ci
            config = await self.get_config_by_id(config_id)
            if config:
                config.is_active = True
                await self.db.commit()
                await self.db.refresh(config)
                logger.info(f"✅ Configuration activée: {config.name}")
            
            return config
            
        except Exception as e:
            await self.db.rollback()
            logger.error(f"❌ Erreur activation: {e}")
            raise
    
    # ============================================================
    # CONTRÔLE DU RÉSEAU
    # ============================================================
    
    async def start_network_control(self, config_id: str = None) -> Dict[str, Any]:
        """Démarre le contrôle complet du réseau"""
        try:
            if config_id:
                config = await self.get_config_by_id(config_id)
            else:
                config = await self.get_active_config()
            
            if not config:
                return {"error": "Aucune configuration réseau active"}
            config.network_cidr = validate_authorized_cidr(config.network_cidr)
            
            logger.info(f"🚀 Démarrage contrôle: {config.network_cidr}")
            
            results = {
                "status": "started",
                "network": config.network_cidr,
                "gateway": config.gateway,
                "timestamp": datetime.now().isoformat(),
                "steps": []
            }
            
            # 1. Découverte
            discovery_result = await self.discovery.discover_network(config.network_cidr)
            results["steps"].append({
                "step": "discovery",
                "status": "success" if "error" not in discovery_result else "error",
                "devices_found": discovery_result.get("total_devices", 0)
            })
            
            # Mettre à jour
            config.devices_count = discovery_result.get("total_devices", 0)
            config.last_scan = datetime.now()
            await self.db.commit()
            
            # 2. Topologie
            topology_result = await self.topology.discover_topology(
                config.network_cidr, config.deep_scan
            )
            results["steps"].append({
                "step": "topology",
                "status": "success" if "error" not in topology_result else "error",
                "connections_found": topology_result.get("total_connections", 0)
            })
            
            # 3. Monitoring
            if config.auto_monitoring:
                asyncio.create_task(
                    self.monitor.start_monitoring(config.network_cidr)
                )
                results["steps"].append({
                    "step": "monitoring",
                    "status": "started",
                    "interval": config.scan_interval
                })
            
            results["status"] = "completed"
            return results
            
        except Exception as e:
            logger.error(f"❌ Erreur contrôle: {e}")
            return {"error": str(e)}
    
    async def test_connection(self, network_cidr: str, gateway: str = None) -> Dict[str, Any]:
        """Teste la connexion au réseau"""
        try:
            import ipaddress
            import ping3
            
            try:
                network = ipaddress.ip_network(network_cidr, strict=False)
            except ValueError as e:
                return {"error": f"CIDR invalide: {e}"}
            
            gateway_result = None
            if gateway:
                try:
                    rtt = ping3.ping(gateway, timeout=2)
                    gateway_result = {
                        "ip": gateway,
                        "reachable": rtt is not None,
                        "rtt": round(rtt * 1000, 2) if rtt else None
                    }
                except:
                    gateway_result = {"ip": gateway, "reachable": False}
            
            scan_result = await self.discovery.discover_network(network_cidr)
            
            return {
                "status": "success",
                "network": network_cidr,
                "total_ips": network.num_addresses - 2,
                "gateway": gateway_result,
                "devices_found": scan_result.get("total_devices", 0),
                "devices": scan_result.get("devices", [])[:10],
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Erreur test: {e}")
            return {"error": str(e)}