from fastapi import APIRouter
from .endpoints import (
    network, diagnostics, alerts, chat, monitoring,
    topology, config, notifications, chat_history
)

router = APIRouter()

router.include_router(network.router, prefix="/network", tags=["Network"])
router.include_router(diagnostics.router, prefix="/diagnostics", tags=["Diagnostics"])
router.include_router(alerts.router, prefix="/alerts", tags=["Alerts"])
router.include_router(chat.router, prefix="/chat", tags=["Chat"])
router.include_router(chat_history.router, prefix="/chat-history", tags=["Chat History"])
router.include_router(monitoring.router, prefix="/monitoring", tags=["Monitoring"])
router.include_router(topology.router, prefix="/topology", tags=["Topology"])
router.include_router(config.router, prefix="/config", tags=["Configuration"])
router.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])