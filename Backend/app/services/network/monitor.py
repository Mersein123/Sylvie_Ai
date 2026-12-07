import asyncio
import time
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict
import ping3
from ping3 import ping
import logging
from app.services.network.discovery import NetworkDiscovery
from app.services.metrics.history_service import HistoryService
from app.services.notifications.alert_manager import AlertManager

logger = logging.getLogger(__name__)


class NetworkMonitor:
    """Surveillance continue du réseau en temps réel avec historique"""
    
    def __init__(self):
        self.devices = {}
        self.historical_data = defaultdict(list)
        self.alerts = []
        self.running = False
        self.discovery = NetworkDiscovery()
        self.monitoring_interval = 30
        self.alert_manager = AlertManager()
        self.alert_thresholds = {
            "ping_timeout": 5000,
            "packet_loss": 20,
            "status_change": True
        }
        
        # Historique
        self.history = HistoryService()
        self.metrics_buffer = []
        self.buffer_size = 10
        self.max_history_size = 10000
        
        # Statistiques
        self.stats = {
            "total_checks": 0,
            "online_checks": 0,
            "offline_checks": 0,
            "start_time": None,
            "last_check": None
        }
        
        logger.info("✅ NetworkMonitor initialisé avec historique")
    
    async def start_monitoring(self, network_cidr: str = None):
        """Démarre la surveillance continue"""
        self.running = True
        self.stats["start_time"] = datetime.now()
        logger.info("🚀 Démarrage du monitoring réseau...")
        
        # Découverte initiale
        if not self.devices:
            discovery_result = await self.discovery.discover_network(network_cidr)
            if "devices" in discovery_result:
                for device in discovery_result["devices"]:
                    self.devices[device["ip"]] = {
                        "ip": device["ip"],
                        "hostname": device.get("hostname", device["ip"]),
                        "device_type": device.get("device_type", "unknown"),
                        "status": "unknown",
                        "last_check": None,
                        "history": [],
                        "first_seen": datetime.now().isoformat(),
                        "open_ports": device.get("open_ports", []),
                        "vendor": device.get("vendor", ""),
                        "os": device.get("os", ""),
                        "consecutive_failures": 0,
                        "rtt": None,
                        "packet_loss": 0
                    }
                    
                    try:
                        self.history.save_device({
                            "device_ip": device["ip"],
                            "device_hostname": device.get("hostname", device["ip"]),
                            "device_type": device.get("device_type", "unknown"),
                            "vendor": device.get("vendor", ""),
                            "mac": device.get("mac", ""),
                            "os": device.get("os", ""),
                            "status": "unknown",
                            "open_ports": device.get("open_ports", [])
                        })
                    except Exception as e:
                        logger.error(f"Erreur sauvegarde device: {e}")
        
        # Boucle de monitoring
        while self.running:
            try:
                await self._check_all_devices()
                await self._check_for_alerts()
                await self._clean_old_history()
                self._flush_metrics_buffer()
                self.stats["last_check"] = datetime.now()
                await asyncio.sleep(self.monitoring_interval)
            except Exception as e:
                logger.error(f"❌ Erreur monitoring: {e}")
                await asyncio.sleep(5)
    
    async def _check_all_devices(self):
        """Vérifie tous les appareils"""
        tasks = []
        for ip in self.devices.keys():
            tasks.append(self._check_device(ip))
        
        results = await asyncio.gather(*tasks)
        
        for ip, result in zip(self.devices.keys(), results):
            if result:
                self._update_device_status(ip, result)
                self.stats["total_checks"] += 1
    
    async def _check_device(self, ip: str) -> Dict[str, Any]:
        """Vérifie un appareil spécifique"""
        result = {
            "ip": ip,
            "success": False,
            "rtt": None,
            "packet_loss": 0,
            "timestamp": datetime.now().isoformat(),
            "rtts": []
        }
        
        try:
            rtts = []
            for _ in range(3):
                try:
                    rtt = ping(ip, timeout=2)
                    if rtt is not None:
                        rtts.append(rtt * 1000)
                except Exception:
                    pass
            
            if rtts:
                result["success"] = True
                result["rtt"] = round(sum(rtts) / len(rtts), 2)
                result["rtt_min"] = round(min(rtts), 2)
                result["rtt_max"] = round(max(rtts), 2)
                result["packet_loss"] = round(((3 - len(rtts)) / 3) * 100, 2)
                result["rtts"] = rtts
                self.stats["online_checks"] += 1
            else:
                result["success"] = False
                result["packet_loss"] = 100
                self.stats["offline_checks"] += 1
                
        except Exception as e:
            logger.error(f"❌ Erreur check device {ip}: {e}")
            result["error"] = str(e)
            self.stats["offline_checks"] += 1
        
        return result
    
    def _update_device_status(self, ip: str, result: Dict):
        """Met à jour le statut d'un appareil et sauvegarde l'historique"""
        device = self.devices[ip]
        previous_status = device["status"]
        
        device["last_check"] = datetime.now()
        device["rtt"] = result.get("rtt")
        device["rtt_min"] = result.get("rtt_min")
        device["rtt_max"] = result.get("rtt_max")
        device["packet_loss"] = result.get("packet_loss", 100)
        
        if result["success"]:
            device["status"] = "online"
            device["consecutive_failures"] = 0
        else:
            device["consecutive_failures"] += 1
            if device["consecutive_failures"] >= 3:
                device["status"] = "offline"
            else:
                device["status"] = "degraded"
        
        history_entry = {
            "timestamp": datetime.now().isoformat(),
            "status": device["status"],
            "rtt": device.get("rtt"),
            "rtt_min": device.get("rtt_min"),
            "rtt_max": device.get("rtt_max"),
            "packet_loss": device.get("packet_loss")
        }
        device["history"].append(history_entry)
        
        if len(device["history"]) > 100:
            device["history"] = device["history"][-100:]
        
        self._save_metric(ip, result)
        
        try:
            self.history.save_device({
                "device_ip": ip,
                "device_hostname": device.get("hostname", ip),
                "device_type": device.get("device_type", "unknown"),
                "vendor": device.get("vendor", ""),
                "mac": device.get("mac", ""),
                "os": device.get("os", ""),
                "status": device["status"],
                "open_ports": device.get("open_ports", [])
            })
        except Exception as e:
            logger.error(f"Erreur sauvegarde device: {e}")
        
        # Alerte si changement de statut
        if previous_status != device["status"] and previous_status != "unknown":
            alert_msg = f"L'appareil {device['hostname']} ({ip}) est passé de {previous_status} à {device['status']}"
            severity = "critical" if device["status"] == "offline" else "warning"
            
            self._add_alert({
                "device_ip": ip,
                "device_name": device["hostname"],
                "severity": severity,
                "message": alert_msg,
                "timestamp": datetime.now().isoformat()
            })
            
            try:
                self.history.save_alert({
                    "device_ip": ip,
                    "device_hostname": device["hostname"],
                    "severity": severity,
                    "message": alert_msg,
                    "details": {
                        "previous_status": previous_status,
                        "new_status": device["status"],
                        "rtt": device.get("rtt"),
                        "packet_loss": device.get("packet_loss")
                    }
                })
            except Exception as e:
                logger.error(f"Erreur sauvegarde alerte: {e}")
        
        # Alerte récupération
        if previous_status == "offline" and device["status"] == "online":
            self._add_alert({
                "device_ip": ip,
                "device_name": device["hostname"],
                "severity": "info",
                "message": f"✅ {device['hostname']} ({ip}) est de nouveau en ligne !",
                "timestamp": datetime.now().isoformat()
            })
    
    def _save_metric(self, ip: str, result: Dict):
        """Sauvegarde une métrique dans le buffer"""
        device = self.devices.get(ip, {})
        metric = {
            "device_ip": ip,
            "device_hostname": device.get("hostname", ip),
            "timestamp": datetime.now(),
            "rtt_avg": result.get("rtt"),
            "rtt_min": result.get("rtt_min"),
            "rtt_max": result.get("rtt_max"),
            "packet_loss": result.get("packet_loss", 0),
            "status": device.get("status", "unknown"),
            "details": {
                "device_type": device.get("device_type"),
                "vendor": device.get("vendor"),
                "open_ports": device.get("open_ports"),
                "consecutive_failures": device.get("consecutive_failures", 0)
            }
        }
        self.metrics_buffer.append(metric)
        
        if len(self.metrics_buffer) >= self.buffer_size:
            self._flush_metrics_buffer()
    
    def _flush_metrics_buffer(self):
        """Vide le buffer de métriques dans la base"""
        if self.metrics_buffer:
            try:
                self.history.save_metrics_batch(self.metrics_buffer)
                logger.debug(f"✅ {len(self.metrics_buffer)} métriques sauvegardées")
                self.metrics_buffer = []
            except Exception as e:
                logger.error(f"❌ Erreur flush metrics: {e}")
    
    def _add_alert(self, alert: Dict):
        """Ajoute une alerte en mémoire et envoie les notifications"""
        self.alerts.append(alert)
        logger.warning(f"🔔 ALERTE: {alert['message']}")
        
        # ✅ CORRECTION : Indentation correcte
        try:
            asyncio.create_task(self.alert_manager.process_alert(alert))
        except Exception as e:
            logger.error(f"Erreur traitement alerte: {e}")
        
        # Limiter les alertes en mémoire
        if len(self.alerts) > 1000:
            self.alerts = self.alerts[-500:]
    
    async def _check_for_alerts(self):
        """Vérifie les conditions d'alerte"""
        for ip, device in self.devices.items():
            # Alerte RTT élevé
            if device.get("rtt") and device["rtt"] > self.alert_thresholds["ping_timeout"]:
                alert_msg = f"Latence élevée sur {device['hostname']}: {device['rtt']:.2f}ms"
                self._add_alert({
                    "device_ip": ip,
                    "device_name": device["hostname"],
                    "severity": "warning",
                    "message": alert_msg,
                    "timestamp": datetime.now().isoformat()
                })
                try:
                    self.history.save_alert({
                        "device_ip": ip,
                        "device_hostname": device["hostname"],
                        "severity": "warning",
                        "message": alert_msg,
                        "details": {"rtt": device["rtt"], "threshold": self.alert_thresholds["ping_timeout"]}
                    })
                except Exception as e:
                    logger.error(f"Erreur sauvegarde alerte: {e}")
            
            # Alerte perte de paquets
            if device.get("packet_loss") and device["packet_loss"] > self.alert_thresholds["packet_loss"]:
                alert_msg = f"Perte de paquets sur {device['hostname']}: {device['packet_loss']:.2f}%"
                self._add_alert({
                    "device_ip": ip,
                    "device_name": device["hostname"],
                    "severity": "warning",
                    "message": alert_msg,
                    "timestamp": datetime.now().isoformat()
                })
                try:
                    self.history.save_alert({
                        "device_ip": ip,
                        "device_hostname": device["hostname"],
                        "severity": "warning",
                        "message": alert_msg,
                        "details": {"packet_loss": device["packet_loss"], "threshold": self.alert_thresholds["packet_loss"]}
                    })
                except Exception as e:
                    logger.error(f"Erreur sauvegarde alerte: {e}")
    
    async def _clean_old_history(self):
        """Nettoie l'historique en mémoire"""
        cutoff = datetime.now() - timedelta(hours=24)
        for ip in self.devices:
            self.devices[ip]["history"] = [
                h for h in self.devices[ip]["history"]
                if datetime.fromisoformat(h["timestamp"]) > cutoff
            ]
    
    def stop_monitoring(self):
        """Arrête le monitoring"""
        self.running = False
        self._flush_metrics_buffer()
        try:
            self.history.close()
        except Exception:
            pass
        logger.info("⏹️ Monitoring arrêté")
    
    def get_status(self) -> Dict[str, Any]:
        """Retourne le statut actuel du réseau"""
        online = sum(1 for d in self.devices.values() if d["status"] == "online")
        offline = sum(1 for d in self.devices.values() if d["status"] == "offline")
        degraded = sum(1 for d in self.devices.values() if d["status"] == "degraded")
        
        uptime = None
        if self.stats["start_time"]:
            uptime = (datetime.now() - self.stats["start_time"]).total_seconds()
        
        return {
            "total_devices": len(self.devices),
            "online": online,
            "offline": offline,
            "degraded": degraded,
            "alerts": len(self.alerts),
            "last_update": datetime.now().isoformat(),
            "devices": self.devices,
            "recent_alerts": self.alerts[-10:] if self.alerts else [],
            "stats": {
                "total_checks": self.stats["total_checks"],
                "online_checks": self.stats["online_checks"],
                "offline_checks": self.stats["offline_checks"],
                "uptime_seconds": uptime,
                "start_time": self.stats["start_time"].isoformat() if self.stats["start_time"] else None,
                "last_check": self.stats["last_check"].isoformat() if self.stats["last_check"] else None
            }
        }
    
    async def rediscover_network(self, network_cidr: str = None):
        """Redécouvre le réseau pour ajouter de nouveaux appareils"""
        result = await self.discovery.discover_network(network_cidr)
        if "devices" in result:
            for device in result["devices"]:
                if device["ip"] not in self.devices:
                    self.devices[device["ip"]] = {
                        "ip": device["ip"],
                        "hostname": device.get("hostname", device["ip"]),
                        "device_type": device.get("device_type", "unknown"),
                        "status": "unknown",
                        "last_check": None,
                        "history": [],
                        "first_seen": datetime.now().isoformat(),
                        "open_ports": device.get("open_ports", []),
                        "vendor": device.get("vendor", ""),
                        "os": device.get("os", ""),
                        "consecutive_failures": 0,
                        "rtt": None,
                        "packet_loss": 0
                    }
                    
                    try:
                        self.history.save_device({
                            "device_ip": device["ip"],
                            "device_hostname": device.get("hostname", device["ip"]),
                            "device_type": device.get("device_type", "unknown"),
                            "vendor": device.get("vendor", ""),
                            "mac": device.get("mac", ""),
                            "os": device.get("os", ""),
                            "status": "unknown",
                            "open_ports": device.get("open_ports", [])
                        })
                    except Exception as e:
                        logger.error(f"Erreur sauvegarde nouveau device: {e}")
                    
                    logger.info(f"🆕 Nouvel appareil découvert: {device['ip']}")
        return result