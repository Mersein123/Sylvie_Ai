from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any, Optional, List
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
import subprocess
import platform
import re
import asyncio
import socket
import ping3
from ping3 import ping
from app.core.security import require_roles
from app.core.network_scope import validate_authorized_target

router = APIRouter()

class PingRequest(BaseModel):
    target: str = Field(min_length=1, max_length=253)
    count: int = Field(default=4, ge=1, le=10)
    timeout: int = Field(default=3, ge=1, le=10)

class TracerouteRequest(BaseModel):
    target: str = Field(min_length=1, max_length=253)
    max_hops: int = Field(default=30, ge=1, le=30)

class PortScanRequest(BaseModel):
    target: str = Field(min_length=1, max_length=253)
    ports: List[int] = Field(
        default_factory=lambda: [22, 80, 443, 3306, 5432, 8080],
        min_length=1,
        max_length=100,
    )
    timeout: int = Field(default=2, ge=1, le=10)

    @field_validator("ports")
    @classmethod
    def validate_ports(cls, ports: List[int]) -> List[int]:
        if any(port < 1 or port > 65535 for port in ports):
            raise ValueError("Les ports doivent être compris entre 1 et 65535")
        if len(ports) != len(set(ports)):
            raise ValueError("La liste des ports ne doit pas contenir de doublons")
        return ports

class DNSLookupRequest(BaseModel):
    hostname: str = Field(min_length=1, max_length=253)

@router.get("/")
async def get_diagnostics():
    """Récupère l'historique des diagnostics"""
    return {"diagnostics": []}

@router.post("/ping", dependencies=[Depends(require_roles("admin", "operator"))])
async def run_ping(request: PingRequest):
    """Exécute un ping vers une cible"""
    target = validate_authorized_target(request.target)
    try:
        results = []
        packet_loss = 0
        rtts = []
        
        for i in range(request.count):
            try:
                rtt = ping(target, timeout=request.timeout)
                if rtt is not None:
                    rtt_ms = rtt * 1000  # Convertir en ms
                    rtts.append(rtt_ms)
                    results.append({
                        "sequence": i + 1,
                        "rtt": round(rtt_ms, 2),
                        "success": True
                    })
                else:
                    packet_loss += 1
                    results.append({
                        "sequence": i + 1,
                        "rtt": None,
                        "success": False
                    })
            except Exception as e:
                packet_loss += 1
                results.append({
                    "sequence": i + 1,
                    "rtt": None,
                    "success": False,
                    "error": str(e)
                })
        
        # Calculer les statistiques
        if rtts:
            rtt_min = min(rtts)
            rtt_avg = sum(rtts) / len(rtts)
            rtt_max = max(rtts)
        else:
            rtt_min = rtt_avg = rtt_max = None
        
        success_rate = ((request.count - packet_loss) / request.count) * 100
        
        return {
            "target": target,
            "count": request.count,
            "timeout": request.timeout,
            "success_rate": round(success_rate, 2),
            "packets_sent": request.count,
            "packets_received": request.count - packet_loss,
            "packet_loss": round((packet_loss / request.count) * 100, 2),
            "rtt_min": round(rtt_min, 2) if rtt_min else None,
            "rtt_avg": round(rtt_avg, 2) if rtt_avg else None,
            "rtt_max": round(rtt_max, 2) if rtt_max else None,
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur ping: {str(e)}")

@router.post("/traceroute", dependencies=[Depends(require_roles("admin", "operator"))])
async def run_traceroute(request: TracerouteRequest):
    """Exécute un traceroute vers une cible"""
    target = validate_authorized_target(request.target)
    try:
        # Déterminer la commande selon l'OS
        is_windows = platform.system().lower() == "windows"
        
        if is_windows:
            cmd = ["tracert", "-d", "-h", str(request.max_hops), target]
        else:
            cmd = ["traceroute", "-n", "-m", str(request.max_hops), target]
        
        # Exécuter la commande
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()
        
        if process.returncode != 0:
            return {
                "target": target,
                "status": "error",
                "error": stderr.decode('utf-8', errors='ignore'),
                "timestamp": datetime.now().isoformat()
            }
        
        # Parser la sortie
        output = stdout.decode('utf-8', errors='ignore')
        hops = []
        
        if is_windows:
            # Parser Windows tracert
            lines = output.split('\n')
            for line in lines:
                # Chercher les lignes avec des IPs
                parts = line.split()
                if len(parts) >= 2:
                    hop_num = parts[0]
                    # Vérifier si c'est un nombre
                    if hop_num.isdigit():
                        hop = int(hop_num)
                        # Récupérer les IPs (sauter les lignes avec * * *)
                        if '*' not in line:
                            ips = [p for p in parts[1:] if re.match(r'\d+\.\d+\.\d+\.\d+', p)]
                            if ips:
                                rtt_match = re.search(r'(\d+)\s*ms', line)
                                rtt = int(rtt_match.group(1)) if rtt_match else None
                                hops.append({
                                    "hop": hop,
                                    "ip": ips[0] if ips else "unknown",
                                    "rtt": rtt,
                                    "hostname": None
                                })
        else:
            # Parser Linux traceroute
            lines = output.split('\n')
            for line in lines:
                parts = line.split()
                if parts and parts[0].isdigit():
                    hop = int(parts[0])
                    ip = None
                    rtt = None
                    
                    # Chercher l'IP
                    for part in parts:
                        if re.match(r'\d+\.\d+\.\d+\.\d+', part):
                            ip = part
                            break
                    
                    # Chercher le RTT
                    rtt_match = re.search(r'(\d+\.\d+)\s*ms', line)
                    if rtt_match:
                        rtt = float(rtt_match.group(1))
                    elif re.search(r'(\d+)\s*ms', line):
                        rtt_match = re.search(r'(\d+)\s*ms', line)
                        if rtt_match:
                            rtt = float(rtt_match.group(1))
                    
                    if ip:
                        hops.append({
                            "hop": hop,
                            "ip": ip,
                            "rtt": round(rtt, 2) if rtt else None,
                            "hostname": None
                        })
        
        return {
            "target": target,
            "status": "success",
            "hops": hops,
            "total_hops": len(hops),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur traceroute: {str(e)}")

@router.post("/portscan", dependencies=[Depends(require_roles("admin", "operator"))])
async def run_port_scan(request: PortScanRequest):
    """Scanne les ports d'une cible"""
    target = validate_authorized_target(request.target)
    try:
        results = []
        
        async def scan_port(port: int) -> Dict:
            try:
                # Créer une connexion socket
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(request.timeout)
                result = sock.connect_ex((target, port))
                sock.close()
                
                # Déterminer le service
                services = {
                    20: "FTP-data",
                    21: "FTP",
                    22: "SSH",
                    23: "Telnet",
                    25: "SMTP",
                    53: "DNS",
                    80: "HTTP",
                    110: "POP3",
                    143: "IMAP",
                    443: "HTTPS",
                    3306: "MySQL",
                    5432: "PostgreSQL",
                    8080: "HTTP-Alt",
                    8443: "HTTPS-Alt"
                }
                
                return {
                    "port": port,
                    "state": "open" if result == 0 else "closed",
                    "service": services.get(port, "unknown"),
                    "banner": None
                }
            except Exception:
                return {
                    "port": port,
                    "state": "error",
                    "service": "unknown",
                    "banner": None
                }
        
        # Scanner les ports en parallèle
        tasks = [scan_port(port) for port in request.ports]
        results = await asyncio.gather(*tasks)
        
        open_ports = [r for r in results if r["state"] == "open"]
        
        return {
            "target": target,
            "ports_scanned": len(request.ports),
            "open_ports": len(open_ports),
            "results": results,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur scan de ports: {str(e)}")

@router.post("/dns", dependencies=[Depends(require_roles("admin", "operator"))])
async def run_dns_lookup(request: DNSLookupRequest):
    """Effectue une résolution DNS"""
    try:
        results = {
            "hostname": request.hostname,
            "ipv4": [],
            "ipv6": [],
            "cname": None,
            "mx": [],
            "ns": [],
            "timestamp": datetime.now().isoformat()
        }
        
        # Résolution IPv4
        try:
            results["ipv4"] = list(set(socket.gethostbyname_ex(request.hostname)[2]))
        except:
            pass
        
        # Résolution IPv6
        try:
            for addr_info in socket.getaddrinfo(request.hostname, None, socket.AF_INET6):
                ipv6 = addr_info[4][0]
                if ipv6 not in results["ipv6"]:
                    results["ipv6"].append(ipv6)
        except:
            pass
        
        # CNAME
        try:
            results["cname"] = socket.gethostbyaddr(results["ipv4"][0])[0] if results["ipv4"] else None
        except:
            pass
        
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur DNS: {str(e)}")

@router.get("/tools")
async def list_tools():
    """Liste tous les outils disponibles"""
    return {
        "tools": [
            {
                "name": "ping",
                "method": "POST",
                "endpoint": "/api/v1/diagnostics/ping",
                "description": "Test de connectivité vers une cible",
                "parameters": {
                    "target": "string (IP ou hostname)",
                    "count": "integer (optionnel, défaut: 4)",
                    "timeout": "integer (optionnel, défaut: 3)"
                }
            },
            {
                "name": "traceroute",
                "method": "POST",
                "endpoint": "/api/v1/diagnostics/traceroute",
                "description": "Trace la route vers une cible",
                "parameters": {
                    "target": "string (IP ou hostname)",
                    "max_hops": "integer (optionnel, défaut: 30)"
                }
            },
            {
                "name": "portscan",
                "method": "POST",
                "endpoint": "/api/v1/diagnostics/portscan",
                "description": "Scanne les ports d'une cible",
                "parameters": {
                    "target": "string (IP ou hostname)",
                    "ports": "array de ports (optionnel)",
                    "timeout": "integer (optionnel, défaut: 2)"
                }
            },
            {
                "name": "dns",
                "method": "POST",
                "endpoint": "/api/v1/diagnostics/dns",
                "description": "Résolution DNS",
                "parameters": {
                    "hostname": "string (domaine à résoudre)"
                }
            }
        ]
    }