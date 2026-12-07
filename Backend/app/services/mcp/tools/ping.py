import subprocess
import asyncio
import re
from typing import Dict, Any, Optional
from ping3 import ping
from app.services.mcp.server import NetworkTool

class PingTool(NetworkTool):
    tool_name = "ping"
    tool_description = "Test de connectivité vers une adresse IP ou un nom d'hôte"
    
    def get_parameters_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "target": {
                    "type": "string",
                    "description": "Adresse IP ou nom d'hôte à pinguer"
                },
                "count": {
                    "type": "integer",
                    "description": "Nombre de paquets à envoyer",
                    "default": 4
                },
                "timeout": {
                    "type": "integer",
                    "description": "Délai d'attente en secondes",
                    "default": 5
                }
            },
            "required": ["target"]
        }
    
    async def execute(
        self,
        target: str,
        count: int = 4,
        timeout: int = 5
    ) -> Dict[str, Any]:
        """Exécute un ping et retourne les résultats structurés"""
        
        result = {
            "target": target,
            "success": False,
            "packets_sent": 0,
            "packets_received": 0,
            "packet_loss": 0,
            "rtt_min": None,
            "rtt_avg": None,
            "rtt_max": None,
            "error": None,
            "raw_output": []
        }
        
        try:
            # Utiliser ping3 pour la version Python
            rtts = []
            
            for i in range(count):
                try:
                    rtt = ping(target, timeout=timeout)
                    if rtt is not None:
                        rtts.append(rtt * 1000)  # Convertir en ms
                        result["packets_received"] += 1
                    result["packets_sent"] += 1
                except Exception as e:
                    result["packets_sent"] += 1
            
            if rtts:
                result["success"] = True
                result["rtt_min"] = min(rtts)
                result["rtt_avg"] = sum(rtts) / len(rtts)
                result["rtt_max"] = max(rtts)
            
            if result["packets_sent"] > 0:
                result["packet_loss"] = (
                    (result["packets_sent"] - result["packets_received"]) /
                    result["packets_sent"] * 100
                )
            
            return result
            
        except Exception as e:
            result["error"] = str(e)
            return result