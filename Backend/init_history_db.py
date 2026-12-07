from app.models.base import Base
from app.models.metrics import MetricHistory, AlertHistory, DeviceHistory
from app.core.config import settings
from sqlalchemy import create_engine
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_history_database():
    """Initialise les tables d'historique"""
    try:
        logger.info(f"Connexion à la base: {settings.DATABASE_URL}")
        engine = create_engine(settings.DATABASE_URL, echo=True)
        Base.metadata.create_all(engine)
        logger.info("✅ Tables d'historique créées avec succès !")
    except Exception as e:
        logger.error(f"❌ Erreur: {e}")
        raise

if __name__ == "__main__":
    init_history_database()