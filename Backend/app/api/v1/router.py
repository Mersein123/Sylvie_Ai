from fastapi import APIRouter, Depends
from .endpoints import (
    auth, network, diagnostics, alerts, chat, monitoring,
    topology, config, notifications, chat_history
)
from app.core.security import get_current_user

router = APIRouter()

router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
router.include_router(
    network.router, prefix="/network", tags=["Network"],
    dependencies=[Depends(get_current_user)]
)
router.include_router(
    diagnostics.router, prefix="/diagnostics", tags=["Diagnostics"],
    dependencies=[Depends(get_current_user)]
)
router.include_router(
    alerts.router, prefix="/alerts", tags=["Alerts"],
    dependencies=[Depends(get_current_user)]
)
router.include_router(
    chat.router, prefix="/chat", tags=["Chat"],
    dependencies=[Depends(get_current_user)]
)
router.include_router(
    chat_history.router, prefix="/chat-history", tags=["Chat History"],
    dependencies=[Depends(get_current_user)]
)
router.include_router(
    monitoring.router, prefix="/monitoring", tags=["Monitoring"],
    dependencies=[Depends(get_current_user)]
)
router.include_router(
    topology.router, prefix="/topology", tags=["Topology"],
    dependencies=[Depends(get_current_user)]
)
router.include_router(
    config.router, prefix="/config", tags=["Configuration"],
    dependencies=[Depends(get_current_user)]
)
router.include_router(
    notifications.router, prefix="/notifications", tags=["Notifications"],
    dependencies=[Depends(get_current_user)]
)