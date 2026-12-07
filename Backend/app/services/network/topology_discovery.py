import asyncio
import socket
import ipaddress
from typing import List, Dict, Any, Optional
from scapy.all import ARP, Ether, srp, IP, ICMP, sr1
from ping3 import ping
import nmap
from loguru import logger
from app.core.config import settings
from app.models.network import Device, Interface

class TopologyDiscovery:
    def __init__(self):
        self.nm = nmap.PortScanner()
    
    async def discover_network(
        self,
        network_cidr: str,
        scan_type: str = "arp"
    ) -> Dict[str, Any]:
        """Découvre les appareils sur un réseau"""
        
        network = ipaddress.ip_network(network_cidr, strict=False)
        
        if scan_type == "arp":
            devices = await self._arp_scan(network)
        elif scan_type == "nmap":
            devices = await self._nmap_scan(network_cidr)
        else:
            devices = await self._ping_scan(network)
        
        return {
            "network": network_cidr,
            "total_hosts": len(devices),
            "devices": devices,
            "scan_type": scan_type
        }
    
    async def _arp_scan(self, network: ipaddress.IPv4Network) -> List[Dict]:
        """Scan ARP pour découvrir les appareils"""
        
        devices = []
        try:
            # Créer une requête ARP
            arp_request = ARP(pdst=str(network))
            broadcast = Ether(dst="ff:ff:ff:ff:ff:ff")
            arp_request_broadcast = broadcast / arp_request
            
            # Envoyer et recevoir
            answered_list = srp(arp_request_broadcast, timeout=2, verbose=False)[0]
            
            for element in answered_list:
                device = {
                    "ip": element[1].psrc,
                    "mac": element[1].hwsrc,
                    "hostname": self._get_hostname(element[1].psrc),
                    "vendor": self._get_vendor_from_mac(element[1].hwsrc),
                    "status": "up",
                    "discovery_method": "arp"
                }
                devices.append(device)
                
        except Exception as e:
            logger.error(f"ARP scan error: {e}")
        
        return devices
    
    async def _ping_scan(self, network: ipaddress.IPv4Network) -> List[Dict]:
        """Scan ICMP ping pour découvrir les appareils"""
        
        devices = []
        semaphore = asyncio.Semaphore(100)  # Limiter les requêtes simultanées
        
        async def check_host(ip: str) -> Optional[Dict]:
            async with semaphore:
                try:
                    response = ping(ip, timeout=1)
                    if response is not None:
                        return {
                            "ip": ip,
                            "hostname": self._get_hostname(ip),
                            "status": "up",
                            "discovery_method": "ping"
                        }
                except Exception:
                    pass
                return None
        
        # Tester en parallèle
        tasks = [check_host(str(host)) for host in network.hosts()]
        results = await asyncio.gather(*tasks)
        
        for result in results:
            if result:
                devices.append(result)
        
        return devices
    
    async def _nmap_scan(self, network_cidr: str) -> List[Dict]:
        """Scan NMAP pour une découverte avancée"""
        
        devices = []
        try:
            self.nm.scan(
                hosts=network_cidr,
                arguments='-sn -T4'  # Ping scan rapide
            )
            
            for host in self.nm.all_hosts():
                device = {
                    "ip": host,
                    "hostname": self.nm[host].hostname(),
                    "status": "up" if self.nm[host].state() == "up" else "down",
                    "mac": self.nm[host].get("mac", ""),
                    "vendor": self.nm[host].get("vendor", {}).get(self.nm[host].get("mac", ""), ""),
                    "discovery_method": "nmap"
                }
                devices.append(device)
                
        except Exception as e:
            logger.error(f"NMAP scan error: {e}")
        
        return devices
    
    def _get_hostname(self, ip: str) -> str:
        """Résout le nom d'hôte"""
        try:
            return socket.gethostbyaddr(ip)[0]
        except socket.herror:
            return ""
    
    def _get_vendor_from_mac(self, mac: str) -> str:
        """Détermine le fabricant depuis l'adresse MAC"""
        # Implémentation simplifiée - utiliser une base OUI
        # Idéalement: utiliser une API ou une base locale
        oui_prefix = mac[:8].upper()
        vendor_db = {
            "00:1A:2B": "Cisco",
            "00:0C:29": "VMware",
            "08:00:27": "VirtualBox",
            "00:50:56": "VMware",
            "FC:AA:14": "Ubiquiti",
            # Ajouter d'autres fabricants...
        }
        return vendor_db.get(oui_prefix, "Inconnu")
    
    async def discover_connections(
        self,
        devices: List[Dict]
    ) -> List[Dict[str, Any]]:
        """Découvre les connexions entre appareils"""
        
        connections = []
        # Utiliser traceroute ou LLDP/CDP pour découvrir les liens
        # Implémentation simplifiée
        
        return connections
    
    async def get_device_interfaces(self, device_ip: str) -> List[Dict]:
        """Récupère les interfaces d'un appareil via SNMP"""
        # À implémenter avec pysnmp
        return []
    
    async def get_full_topology(self, network_cidr: str) -> Dict[str, Any]:
        """Obtenir la topologie complète du réseau"""
        
        # Découvrir les appareils
        discovery_result = await self.discover_network(network_cidr)
        devices = discovery_result["devices"]
        
        # Découvrir les connexions
        connections = await self.discover_connections(devices)
        
        # Enrichir avec les interfaces
        for device in devices:
            if device["status"] == "up":
                interfaces = await self.get_device_interfaces(device["ip"])
                if interfaces:
                    device["interfaces"] = interfaces
        
        return {
            "network": network_cidr,
            "devices": devices,
            "connections": connections,
            "timestamp": datetime.now().isoformat()
        }