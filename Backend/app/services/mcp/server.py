import asyncio
import json
from typing import Dict, Any, List, Callable
from loguru import logger
from app.core.config import settings
import importlib
import inspect
from pathlib import Path

class MCPServer:
    """Serveur MCP pour l'exposition des outils réseau"""
    
    def __init__(self):
        self.tools = {}
        self.resources = {}
        self._load_tools()
    
    def _load_tools(self):
        """Charge tous les outils depuis le dossier tools"""
        tools_dir = Path(settings.MCP_TOOLS_DIR)
        if not tools_dir.exists():
            logger.warning(f"Tools directory not found: {tools_dir}")
            return
        
        for file_path in tools_dir.glob("*.py"):
            if file_path.name.startswith("__"):
                continue
            module_name = file_path.stem
            try:
                spec = importlib.util.spec_from_file_location(module_name, file_path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                for name, obj in inspect.getmembers(module):
                    if inspect.isclass(obj) and hasattr(obj, 'tool_name'):
                        tool_instance = obj()
                        self.tools[tool_instance.tool_name] = tool_instance
                        logger.info(f"Loaded tool: {tool_instance.tool_name}")
            except Exception as e:
                logger.error(f"Error loading tool {file_path}: {e}")
    
    async def call_tool(self, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Appelle un outil spécifique"""
        if tool_name not in self.tools:
            return {"error": f"Tool '{tool_name}' not found"}
        
        try:
            tool = self.tools[tool_name]
            result = await tool.execute(**params)
            return {"success": True, "result": result}
        except Exception as e:
            logger.error(f"Tool execution error: {e}")
            return {"success": False, "error": str(e)}
    
    async def get_tools_schema(self) -> List[Dict[str, Any]]:
        """Retourne le schéma de tous les outils pour le LLM"""
        schemas = []
        for name, tool in self.tools.items():
            schemas.append(tool.get_schema())
        return schemas
    
    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Traite une requête MCP"""
        method = request.get("method")
        params = request.get("params", {})
        
        if method == "tools/list":
            return {"tools": await self.get_tools_schema()}
        elif method == "tools/call":
            return await self.call_tool(params.get("name"), params.get("arguments", {}))
        elif method == "resources/list":
            return {"resources": await self.list_resources()}
        else:
            return {"error": f"Unknown method: {method}"}
    
    async def list_resources(self) -> List[Dict[str, Any]]:
        """Liste les ressources disponibles"""
        # À implémenter: ressources réseau (configs, logs, etc.)
        return []

# Outil de base (exemple)
class NetworkTool:
    """Classe de base pour les outils réseau"""
    
    tool_name: str = "base"
    tool_description: str = "Outil réseau de base"
    
    def get_schema(self) -> Dict[str, Any]:
        return {
            "name": self.tool_name,
            "description": self.tool_description,
            "parameters": self.get_parameters_schema()
        }
    
    def get_parameters_schema(self) -> Dict[str, Any]:
        return {}
    
    async def execute(self, **kwargs) -> Dict[str, Any]:
        raise NotImplementedError