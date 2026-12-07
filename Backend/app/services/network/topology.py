import ipaddress
import socket
import asyncio
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import networkx as nx
import json
import logging
from collections import defaultdict
from app.services.network.discovery import NetworkDiscovery
from app.services.network.monitor import NetworkMonitor

logger = logging.getLogger(__name__)

class TopologyService:
    """Service de découverte et visualisation de la topologie réseau"""
    
    def __init__(self):
        self.discovery = NetworkDiscovery()
        self.monitor = NetworkMonitor()
        self.graph = nx.Graph()
        self.devices = {}
        self.connections = []
        self.last_scan = None
        
    async def discover_topology(self, network_cidr: str = None, deep_scan: bool = False) -> Dict[str, Any]:
        """
        Découvre la topologie complète du réseau
        
        Args:
            network_cidr: Réseau à scanner (ex: 192.168.1.0/24)
            deep_scan: Scan approfondi (traceroute, ports, etc.)
        """
        try:
            logger.info(f"🗺️ Découverte de la topologie: {network_cidr or 'auto-détecté'}")
            
            # 1. Découvrir les appareils
            discovery_result = await self.discovery.discover_network(network_cidr)
            if "error" in discovery_result:
                return discovery_result
            
            devices = discovery_result.get("devices", [])
            self.devices = {d["ip"]: d for d in devices}
            
            # 2. Créer le graphe
            self.graph = nx.Graph()
            
            # Ajouter les noeuds (appareils)
            for device in devices:
                self.graph.add_node(
                    device["ip"],
                    hostname=device.get("hostname", device["ip"]),
                    device_type=device.get("device_type", "unknown"),
                    vendor=device.get("vendor", ""),
                    status=device.get("status", "unknown"),
                    mac=device.get("mac", ""),
                    os=device.get("os", ""),
                    open_ports=device.get("open_ports", [])
                )
            
            # 3. Découvrir les connexions
            if deep_scan:
                connections = await self._discover_connections_deep(devices)
            else:
                connections = await self._discover_connections_basic(devices)
            
            # Ajouter les arêtes (connexions)
            for conn in connections:
                self.graph.add_edge(
                    conn["source"],
                    conn["target"],
                    type=conn.get("type", "unknown"),
                    weight=conn.get("weight", 1),
                    latency=conn.get("latency", None)
                )
                self.connections.append(conn)
            
            self.last_scan = datetime.now()
            
            # 4. Analyser la topologie
            analysis = self._analyze_topology()
            
            return {
                "status": "success",
                "network": network_cidr or "auto-detected",
                "total_devices": len(devices),
                "total_connections": len(connections),
                "devices": devices,
                "connections": connections,
                "analysis": analysis,
                "graph_data": self._graph_to_json(),
                "scan_type": "deep" if deep_scan else "basic",
                "scanned_at": self.last_scan.isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Erreur découverte topologie: {e}")
            return {"error": str(e)}
    
    async def _discover_connections_basic(self, devices: List[Dict]) -> List[Dict]:
        """Découverte basique des connexions (subnet)"""
        connections = []
        ips = [d["ip"] for d in devices]
        
        # Connexion basée sur les sous-réseaux
        subnets = defaultdict(list)
        for device in devices:
            ip_parts = device["ip"].split('.')
            subnet = f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}.0/24"
            subnets[subnet].append(device["ip"])
        
        # Créer des connexions au sein du même sous-réseau
        for subnet, subnet_ips in subnets.items():
            if len(subnet_ips) > 1:
                # Connecter les appareils entre eux
                for i in range(len(subnet_ips)):
                    for j in range(i + 1, len(subnet_ips)):
                        connections.append({
                            "source": subnet_ips[i],
                            "target": subnet_ips[j],
                            "type": "subnet",
                            "weight": 1,
                            "subnet": subnet
                        })
        
        return connections
    
    async def _discover_connections_deep(self, devices: List[Dict]) -> List[Dict]:
        """Découverte approfondie des connexions (traceroute)"""
        connections = []
        
        # Traceroute vers la passerelle
        gateway = self.discovery.get_network_info().get("gateway")
        if gateway:
            for device in devices:
                if device["ip"] != gateway:
                    try:
                        hops = await self._traceroute_async(device["ip"])
                        if hops:
                            for i in range(len(hops) - 1):
                                connections.append({
                                    "source": hops[i],
                                    "target": hops[i + 1],
                                    "type": "traceroute",
                                    "weight": 1,
                                    "latency": None
                                })
                    except:
                        pass
        
        # Connexions basiques complémentaires
        basic_connections = await self._discover_connections_basic(devices)
        connections.extend(basic_connections)
        
        return connections
    
    async def _traceroute_async(self, target: str) -> List[str]:
        """Effectue un traceroute asynchrone vers une cible"""
        import subprocess
        import platform
        
        try:
            if platform.system() == "Windows":
                cmd = ["tracert", "-d", "-h", "10", target]
            else:
                cmd = ["traceroute", "-n", "-m", "10", target]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, _ = await process.communicate()
            output = stdout.decode('utf-8', errors='ignore')
            
            # Extraire les IPs
            ips = []
            for line in output.split('\n'):
                if 'ms' in line or 'ms' in line.lower():
                    import re
                    ip_match = re.search(r'\d+\.\d+\.\d+\.\d+', line)
                    if ip_match:
                        ips.append(ip_match.group())
            
            return ips
        except:
            return []
    
    def _analyze_topology(self) -> Dict[str, Any]:
        """Analyse la topologie du réseau"""
        if not self.graph.nodes():
            return {"error": "Aucun nœud dans la topologie"}
        
        analysis = {
            "nodes_count": self.graph.number_of_nodes(),
            "edges_count": self.graph.number_of_edges(),
            "is_connected": nx.is_connected(self.graph) if self.graph.number_of_nodes() > 0 else False,
            "density": nx.density(self.graph) if self.graph.number_of_nodes() > 0 else 0,
        }
        
        # Degré moyen
        if self.graph.nodes():
            degrees = [d for n, d in self.graph.degree()]
            analysis["avg_degree"] = sum(degrees) / len(degrees) if degrees else 0
        
        # Détection des hubs (appareils centraux)
        if self.graph.nodes():
            centrality = nx.degree_centrality(self.graph)
            sorted_centrality = sorted(centrality.items(), key=lambda x: x[1], reverse=True)
            analysis["hubs"] = [
                {"ip": ip, "centrality": round(score, 3)}
                for ip, score in sorted_centrality[:5]
            ]
        
        # Diamètre (plus court chemin le plus long)
        if nx.is_connected(self.graph) and self.graph.number_of_nodes() > 1:
            try:
                analysis["diameter"] = nx.diameter(self.graph)
            except:
                analysis["diameter"] = None
        
        # Types d'appareils
        device_types = defaultdict(int)
        for node, data in self.graph.nodes(data=True):
            d_type = data.get("device_type", "unknown")
            device_types[d_type] += 1
        analysis["device_types"] = dict(device_types)
        
        return analysis
    
    def _graph_to_json(self) -> Dict[str, Any]:
        """Convertit le graphe en JSON pour la visualisation"""
        nodes = []
        edges = []
        
        for node, data in self.graph.nodes(data=True):
            nodes.append({
                "id": node,
                "hostname": data.get("hostname", node),
                "device_type": data.get("device_type", "unknown"),
                "vendor": data.get("vendor", ""),
                "status": data.get("status", "unknown"),
                "mac": data.get("mac", ""),
                "os": data.get("os", ""),
                "open_ports": data.get("open_ports", []),
                "label": data.get("hostname", node)
            })
        
        for u, v, data in self.graph.edges(data=True):
            edges.append({
                "source": u,
                "target": v,
                "type": data.get("type", "unknown"),
                "weight": data.get("weight", 1)
            })
        
        return {
            "nodes": nodes,
            "edges": edges
        }
    
    def get_topology_status(self) -> Dict[str, Any]:
        """Retourne le statut actuel de la topologie"""
        return {
            "devices_count": len(self.devices),
            "connections_count": len(self.connections),
            "last_scan": self.last_scan.isoformat() if self.last_scan else None,
            "graph_nodes": self.graph.number_of_nodes(),
            "graph_edges": self.graph.number_of_edges()
        }
    
    def get_device_connections(self, device_ip: str) -> List[Dict]:
        """Récupère les connexions d'un appareil spécifique"""
        connections = []
        for conn in self.connections:
            if conn["source"] == device_ip or conn["target"] == device_ip:
                connections.append(conn)
        return connections
    
    def get_subnet_analysis(self) -> Dict[str, Any]:
        """Analyse les sous-réseaux"""
        subnets = defaultdict(list)
        for device in self.devices.values():
            ip_parts = device["ip"].split('.')
            subnet = f"{ip_parts[0]}.{ip_parts[1]}.{ip_parts[2]}.0/24"
            subnets[subnet].append(device["ip"])
        
        return {
            "total_subnets": len(subnets),
            "subnets": {
                subnet: {
                    "devices": ips,
                    "count": len(ips)
                }
                for subnet, ips in subnets.items()
            }
        }