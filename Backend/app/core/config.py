from pydantic_settings import BaseSettings
from typing import Optional, List
from pydantic import SecretStr


class Settings(BaseSettings):
    # ═══════════════════════════════════════════════════════════
    # APPLICATION
    # ═══════════════════════════════════════════════════════════
    
    APP_NAME: str = "Network AI Assistant"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"
    
    # ═══════════════════════════════════════════════════════════
    # API
    # ═══════════════════════════════════════════════════════════
    
    API_V1_PREFIX: str = "/api/v1"
    SECRET_KEY: Optional[SecretStr] = None
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    CREDENTIALS_ENCRYPTION_KEY_FILE: str = "/run/secrets/credentials_encryption_key"
    
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8000",
    ]
    
    # ═══════════════════════════════════════════════════════════
    # DATABASE
    # ═══════════════════════════════════════════════════════════
    
    # Async (pour FastAPI)
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/network_ai"
    
    # Sync (pour migrations et scripts)
    SYNC_DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/network_ai"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # ═══════════════════════════════════════════════════════════
    # VECTOR STORE (RAG)
    # ═══════════════════════════════════════════════════════════
    
    CHROMA_PERSIST_DIR: str = "./data/chroma"
    CHROMA_COLLECTION_NAME: str = "network_documents"
    
    # ═══════════════════════════════════════════════════════════
    # OLLAMA (LLM)
    # ═══════════════════════════════════════════════════════════
    
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2:3b"
    OLLAMA_EMBEDDING_MODEL: str = "nomic-embed-text"
    
    # ═══════════════════════════════════════════════════════════
    # MCP SERVER
    # ═══════════════════════════════════════════════════════════
    
    MCP_SERVER_PORT: int = 8080
    MCP_TOOLS_DIR: str = "./app/services/mcp/tools"
    
    # ═══════════════════════════════════════════════════════════
    # CONFIGURATION RÉSEAU & MONITORING
    # ═══════════════════════════════════════════════════════════
    
    # Réseau à surveiller (CIDR) - À MODIFIER SELON VOTRE RÉSEAU
    NETWORK_CIDR: Optional[str] = None
    
    # Intervalle de monitoring (secondes)
    MONITORING_INTERVAL: int = 30
    
    # Seuils d'alerte
    PING_TIMEOUT: int = 5000
    PACKET_LOSS_THRESHOLD: int = 20
    MAX_CONSECUTIVE_FAILURES: int = 3
    
    # Équipements à ignorer
    IGNORE_IPS: List[str] = []
    
    # Ports courants à scanner
    COMMON_PORTS: List[int] = [
        22, 23, 53, 67, 68, 80, 161, 162, 443,
        3306, 3389, 5432, 8080, 8443,
    ]
    
    # ═══════════════════════════════════════════════════════════
    # CREDENTIALS POUR LES ÉQUIPEMENTS
    # ═══════════════════════════════════════════════════════════
    
    # SNMP
    SNMP_COMMUNITY: Optional[str] = None
    SNMP_VERSION: str = "2c"
    
    # SSH
    SSH_USERNAME: Optional[str] = None
    SSH_PASSWORD: Optional[str] = None
    SSH_PORT: int = 22
    
    # Telnet
    TELNET_USERNAME: Optional[str] = None
    TELNET_PASSWORD: Optional[str] = None
    TELNET_PORT: int = 23
    
    # ═══════════════════════════════════════════════════════════
    # DÉTECTION ET CLASSIFICATION
    # ═══════════════════════════════════════════════════════════
    
    KNOWN_DEVICES: List[str] = []
    
    DEVICE_TYPE_MAPPING: dict = {
        "22": "server",
        "80": "server",
        "443": "server",
        "23": "switch",
        "161": "switch",
        "162": "switch",
        "53": "server",
        "67": "router",
        "68": "router",
        "3306": "database",
        "5432": "database",
    }
    
    # ═══════════════════════════════════════════════════════════
    # ALERTES ET HISTORIQUE
    # ═══════════════════════════════════════════════════════════
    
    ALERT_CHECK_INTERVAL: int = 60
    MAX_ALERTS_PER_DEVICE: int = 10
    ALERT_RETENTION_DAYS: int = 30
    HISTORY_RETENTION_HOURS: int = 24
    METRICS_RETENTION_DAYS: int = 7
    
    # ═══════════════════════════════════════════════════════════
    # NOTIFICATIONS EMAIL
    # ═══════════════════════════════════════════════════════════
    
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_USE_TLS: bool = True
    SMTP_FROM_EMAIL: str = "network-ai@localhost"
    SMTP_FROM_NAME: str = "Network AI Assistant"
    
    ALERT_EMAIL_RECIPIENTS: List[str] = []
    ALERT_EMAIL_CRITICAL_ONLY: bool = True
    ALERT_EMAIL_COOLDOWN_MINUTES: int = 15
    ALERT_EMAIL_ENABLED: bool = False
    
    # ═══════════════════════════════════════════════════════════
    # AUTRES NOTIFICATIONS
    # ═══════════════════════════════════════════════════════════
    
    NOTIFICATION_WEBHOOK_URL: Optional[str] = None
    NOTIFICATION_SLACK: Optional[str] = None
    NOTIFICATION_TEAMS: Optional[str] = None
    
    # ═══════════════════════════════════════════════════════════
    # PERFORMANCE
    # ═══════════════════════════════════════════════════════════
    
    MAX_CONCURRENT_PINGS: int = 20
    SCAN_TIMEOUT: int = 10
    PING_TIMEOUT_SECONDS: int = 2
    
    # ═══════════════════════════════════════════════════════════
    # LOGGING
    # ═══════════════════════════════════════════════════════════
    
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()