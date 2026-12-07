from fastapi import APIRouter, HTTPException
from typing import List, Optional

from app.schemas.network_config import NetworkConfigCreate, NetworkConfigUpdate, NetworkConfigTest
from app.services.network.config_service import NetworkConfigService

router = APIRouter()

@router.post("/")
async def create_network_config(config: NetworkConfigCreate):
    """Crée une nouvelle configuration réseau"""
    async with NetworkConfigService() as service:
        try:
            result = await service.create_config(config.dict())
            return {
                "status": "success",
                "message": "Configuration réseau créée",
                "config": result.to_dict()
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

@router.get("/")
async def get_all_configs():
    """Récupère toutes les configurations"""
    async with NetworkConfigService() as service:
        configs = await service.get_all_configs()
        return {
            "total": len(configs),
            "configs": [c.to_dict() for c in configs]
        }

@router.get("/active")
async def get_active_config():
    """Récupère la configuration active"""
    async with NetworkConfigService() as service:
        config = await service.get_active_config()
        if not config:
            raise HTTPException(status_code=404, detail="Aucune configuration active")
        return config.to_dict()

@router.get("/{config_id}")
async def get_config(config_id: str):
    """Récupère une configuration par ID"""
    async with NetworkConfigService() as service:
        config = await service.get_config_by_id(config_id)
        if not config:
            raise HTTPException(status_code=404, detail="Configuration non trouvée")
        return config.to_dict()

@router.put("/{config_id}")
async def update_config(config_id: str, config: NetworkConfigUpdate):
    """Met à jour une configuration"""
    async with NetworkConfigService() as service:
        result = await service.update_config(config_id, config.dict(exclude_unset=True))
        if not result:
            raise HTTPException(status_code=404, detail="Configuration non trouvée")
        return {
            "status": "success",
            "message": "Configuration mise à jour",
            "config": result.to_dict()
        }

@router.delete("/{config_id}")
async def delete_config(config_id: str):
    """Supprime une configuration"""
    async with NetworkConfigService() as service:
        success = await service.delete_config(config_id)
        if not success:
            raise HTTPException(status_code=404, detail="Configuration non trouvée")
        return {"status": "success", "message": "Configuration supprimée"}

@router.post("/{config_id}/activate")
async def activate_config(config_id: str):
    """Active une configuration"""
    async with NetworkConfigService() as service:
        result = await service.activate_config(config_id)
        if not result:
            raise HTTPException(status_code=404, detail="Configuration non trouvée")
        return {
            "status": "success",
            "message": "Configuration activée",
            "config": result.to_dict()
        }

@router.post("/start")
async def start_network_control(config_id: Optional[str] = None):
    """Démarre le contrôle du réseau"""
    async with NetworkConfigService() as service:
        result = await service.start_network_control(config_id)
        return result

@router.post("/test")
async def test_network_connection(test: NetworkConfigTest):
    """Teste la connexion au réseau"""
    async with NetworkConfigService() as service:
        result = await service.test_connection(test.network_cidr, test.gateway)
        return result

@router.get("/status/network")
async def get_network_status():
    """Récupère le statut du réseau"""
    async with NetworkConfigService() as service:
        config = await service.get_active_config()
        if not config:
            return {"status": "no_config"}
        
        return {
            "status": "active",
            "config": {
                "name": config.name,
                "network_cidr": config.network_cidr,
                "gateway": config.gateway,
                "devices_count": config.devices_count,
                "last_scan": config.last_scan.isoformat() if config.last_scan else None
            }
        }