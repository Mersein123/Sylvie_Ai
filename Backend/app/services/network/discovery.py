import ipaddress
import socket
import subprocess
import platform
import re
from typing import List, Dict, Any, Optional
from datetime import datetime
import netifaces
import asyncio
import ping3
from ping3 import ping
import logging

logger = logging.getLogger(__name__)

class NetworkDiscovery:
    """Découverte automatique du réseau et des appareils (sans Nmap)"""
    
    def __init__(self):
        self.discovered_devices = []
        self.scapy_available = False
        
        # Tentative d'import de Scapy
        try:
            from scapy.all import ARP, Ether, srp
            self.scapy_available = True
            logger.info("✅ Scapy disponible pour la découverte réseau")
        except ImportError:
            logger.warning("⚠️ Scapy non disponible, utilisation de ping scan (plus lent)")
        except Exception as e:
            logger.warning(f"⚠️ Erreur chargement Scapy: {e}")
    
    def get_local_network(self) -> Dict[str, str]:
        """Récupère le réseau local avec son masque"""
        try:
            interfaces = netifaces.interfaces()
            for iface in interfaces:
                addrs = netifaces.ifaddresses(iface)
                if netifaces.AF_INET in addrs:
                    for addr in addrs[netifaces.AF_INET]:
                        if 'addr' in addr and 'netmask' in addr:
                            ip = addr['addr']
                            # Ignorer les IPs de loopback et APIPA
                            if ip != '127.0.0.1' and not ip.startswith('169.254'):
                                netmask = addr['netmask']
                                # Calculer le CIDR
                                cidr = sum([bin(int(x)).count('1') for x in netmask.split('.')])
                                network = f"{ip}/{cidr}"
                                logger.info(f"📡 Réseau local détecté: {network} (interface: {iface})")
                                return {
                                    "ip": ip,
                                    "netmask": netmask,
                                    "network": network,
                                    "cidr": cidr,
                                    "interface": iface
                                }
            logger.warning("⚠️ Aucun réseau local détecté")
            return {}
        except Exception as e:
            logger.error(f"❌ Erreur récupération réseau local: {e}")
            return {}
    
    async def discover_network(self, network_cidr: str = None) -> Dict[str, Any]:
        """Découvre tous les appareils sur le réseau"""
        try:
            # Si aucun réseau n'est spécifié, utiliser le réseau local
            if not network_cidr:
                local_net = self.get_local_network()
                if local_net:
                    network_cidr = local_net['network']
                else:
                    return {"error": "Impossible de détecter le réseau local"}
            
            logger.info(f"🔍 Découverte du réseau: {network_cidr}")
            
            devices = []
            method = "unknown"
            
            # Méthode 1: Scapy ARP scan (plus rapide et plus précis)
            if self.scapy_available:
                try:
                    from scapy.all import ARP, Ether, srp
                    network = ipaddress.ip_network(network_cidr, strict=False)
                    
                    # Créer et envoyer la requête ARP
                    arp_request = ARP(pdst=str(network))
                    broadcast = Ether(dst="ff:ff:ff:ff:ff:ff")
                    arp_request_broadcast = broadcast / arp_request
                    
                    logger.info("📡 Scan ARP en cours...")
                    answered_list = srp(arp_request_broadcast, timeout=3, verbose=False)[0]
                    
                    for element in answered_list:
                        device = {
                            "ip": element[1].psrc,
                            "hostname": self._get_hostname(element[1].psrc),
                            "status": "up",
                            "mac": element[1].hwsrc,
                            "vendor": self._get_vendor_from_mac(element[1].hwsrc),
                            "os": "Inconnu",
                            "open_ports": [],
                            "device_type": "unknown",
                            "last_seen": datetime.now().isoformat()
                        }
                        devices.append(device)
                    
                    method = "scapy"
                    logger.info(f"✅ Scapy ARP scan terminé: {len(devices)} appareils trouvés")
                    
                except Exception as e:
                    logger.warning(f"⚠️ Erreur Scapy: {e}, passage en mode ping scan")
                    self.scapy_available = False
                    devices = []
            
            # Méthode 2: Ping scan (fallback)
            if not self.scapy_available and not devices:
                logger.info("📡 Ping scan en cours (cela peut prendre quelques secondes)...")
                devices = await self._ping_scan(network_cidr)
                method = "ping"
                logger.info(f"✅ Ping scan terminé: {len(devices)} appareils trouvés")
            
            # Enrichir avec des informations supplémentaires
            logger.info("📊 Enrichissement des données...")
            for device in devices:
                if device["status"] == "up":
                    # Ping pour vérifier la connectivité
                    try:
                        rtt = ping(device["ip"], timeout=2)
                        if rtt:
                            device["rtt"] = round(rtt * 1000, 2)
                    except:
                        pass
                    
                    # Scan des ports ouverts (limité pour la performance)
                    try:
                        open_ports = await self._scan_common_ports(device["ip"])
                        device["open_ports"] = open_ports
                        device["device_type"] = self._guess_device_type_from_ports(open_ports)
                    except:
                        pass
            
            self.discovered_devices = devices
            
            return {
                "network": network_cidr,
                "total_devices": len(devices),
                "online_devices": sum(1 for d in devices if d["status"] == "up"),
                "devices": devices,
                "discovered_at": datetime.now().isoformat(),
                "network_info": self.get_network_info(),
                "method": method
            }
            
        except Exception as e:
            logger.error(f"❌ Erreur découverte réseau: {e}")
            return {"error": str(e)}
    
    async def _ping_scan(self, network_cidr: str) -> List[Dict]:
        """Scan ICMP ping pour découvrir les appareils"""
        devices = []
        network = ipaddress.ip_network(network_cidr, strict=False)
        semaphore = asyncio.Semaphore(50)
        
        async def check_host(ip: str):
            async with semaphore:
                try:
                    rtt = ping(ip, timeout=1)
                    if rtt is not None:
                        return {
                            "ip": ip,
                            "hostname": self._get_hostname(ip),
                            "status": "up",
                            "mac": "",
                            "vendor": "",
                            "os": "Inconnu",
                            "open_ports": [],
                            "device_type": "unknown",
                            "last_seen": datetime.now().isoformat()
                        }
                except:
                    pass
                return None
        
        # Exécuter les pings en parallèle
        tasks = [check_host(str(host)) for host in network.hosts()]
        results = await asyncio.gather(*tasks)
        
        for result in results:
            if result:
                devices.append(result)
        
        return devices
    
    async def _scan_common_ports(self, ip: str) -> List[Dict]:
        """Scanne les ports courants avec socket"""
        common_ports = [22, 23, 53, 67, 68, 80, 161, 162, 443, 3306, 3389, 5432, 8080, 8443]
        open_ports = []
        
        for port in common_ports:
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(0.3)
                result = sock.connect_ex((ip, port))
                sock.close()
                
                if result == 0:
                    services = {
                        22: "SSH", 23: "Telnet", 53: "DNS", 67: "DHCP",
                        68: "DHCP", 80: "HTTP", 161: "SNMP", 162: "SNMP-Trap",
                        443: "HTTPS", 3306: "MySQL", 3389: "RDP",
                        5432: "PostgreSQL", 8080: "HTTP-Alt", 8443: "HTTPS-Alt"
                    }
                    open_ports.append({
                        "port": port,
                        "service": services.get(port, "Unknown")
                    })
            except:
                pass
        
        return open_ports
    
    def _guess_device_type_from_ports(self, open_ports: List[Dict]) -> str:
        """Devine le type d'appareil à partir des ports ouverts"""
        port_set = {p["port"] for p in open_ports}
        
        if 161 in port_set or 162 in port_set:
            return "switch"  # SNMP = équipement réseau
        elif 22 in port_set and (80 in port_set or 443 in port_set):
            return "server"  # SSH + HTTP = serveur Linux
        elif 23 in port_set:
            return "switch"  # Telnet = ancien équipement réseau
        elif 67 in port_set or 68 in port_set:
            return "router"  # DHCP = routeur
        elif 3306 in port_set or 5432 in port_set:
            return "database"  # MySQL/PostgreSQL = serveur de base de données
        elif 80 in port_set or 443 in port_set:
            return "webserver"  # HTTP/HTTPS = serveur web
        elif 3389 in port_set:
            return "workstation"  # RDP = poste Windows
        else:
            return "unknown"
    
    def _get_hostname(self, ip: str) -> str:
        """Résout le nom d'hôte"""
        try:
            return socket.gethostbyaddr(ip)[0]
        except:
            return ""
    
    def _get_vendor_from_mac(self, mac: str) -> str:
        """Détermine le fabricant depuis l'adresse MAC"""
        oui_prefix = mac[:8].upper() if mac else ""
        vendor_db = {
            "00:00:0C": "Cisco",
            "00:01:42": "Cisco",
            "00:05:5E": "Cisco",
            "00:0C:29": "VMware",
            "00:1A:2B": "Cisco",
            "00:1D:0B": "Dell",
            "00:1E:37": "HP",
            "00:23:AE": "Intel",
            "00:50:56": "VMware",
            "08:00:27": "VirtualBox",
            "10:FE:ED": "Ubiquiti",
            "14:CC:20": "Ubiquiti",
            "18:E8:29": "Ubiquiti",
            "20:4A:3F": "Ubiquiti",
            "24:4B:FE": "Ubiquiti",
            "44:6D:57": "Ubiquiti",
            "70:4D:7B": "Ubiquiti",
            "78:8B:F5": "Ubiquiti",
            "80:2A:A8": "Ubiquiti",
            "84:2B:2B": "Ubiquiti",
            "A0:F3:C1": "Ubiquiti",
            "B0:6D:DE": "Ubiquiti",
            "BC:DD:C2": "Ubiquiti",
            "C4:E9:84": "Ubiquiti",
            "D4:CA:6D": "Ubiquiti",
            "E0:63:DA": "Ubiquiti",
            "E4:8D:8C": "Ubiquiti",
            "EC:8B:CF": "Ubiquiti",
            "F4:92:BF": "Ubiquiti",
            "FC:EC:DA": "Ubiquiti",
            "FC:AA:14": "Ubiquiti",
            "00:11:22": "Dell",
            "00:15:5D": "Microsoft",
            "00:1E:37": "HP",
            "00:23:AE": "Intel",
        }
        return vendor_db.get(oui_prefix, "Inconnu")
    
    def get_network_info(self) -> Dict[str, Any]:
        """Récupère les informations réseau complètes"""
        info = {
            "interfaces": [],
            "dns_servers": [],
            "gateway": None,
            "hostname": socket.gethostname(),
            "system": platform.system(),
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            # Interfaces réseau
            interfaces = netifaces.interfaces()
            for iface in interfaces:
                addrs = netifaces.ifaddresses(iface)
                if netifaces.AF_INET in addrs:
                    for addr in addrs[netifaces.AF_INET]:
                        if 'addr' in addr:
                            info["interfaces"].append({
                                "name": iface,
                                "ip": addr.get('addr'),
                                "netmask": addr.get('netmask'),
                                "broadcast": addr.get('broadcast')
                            })
            
            # Passerelle
            gateways = netifaces.gateways()
            if 'default' in gateways and netifaces.AF_INET in gateways['default']:
                info["gateway"] = gateways['default'][netifaces.AF_INET][0]
            
            # Serveurs DNS (Windows)
            if platform.system() == "Windows":
                try:
                    result = subprocess.run(['nslookup', 'localhost'], capture_output=True, text=True)
                    for line in result.stdout.split('\n'):
                        if 'Address:' in line and '#' not in line:
                            dns = line.split('Address:')[1].strip()
                            if dns and dns not in info["dns_servers"]:
                                info["dns_servers"].append(dns)
                except:
                    pass
            
        except Exception as e:
            logger.error(f"❌ Erreur récupération infos réseau: {e}")
        
        return info