"""
Script d'initialisation des tables avec engine synchrone
Utilise psycopg2 au lieu d'asyncpg pour les migrations
"""
import os
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.models.base import Base
from app.models.network_config import NetworkConfig
from app.models.metrics import MetricHistory, AlertHistory, DeviceHistory
from app.models.network import Device, Interface, InterfaceMetrics, Topology, Diagnostic, Alert

# ═══════════════════════════════════════════════════════════
# CONFIGURATION DE LA BASE DE DONNÉES
# ═══════════════════════════════════════════════════════════

# URL synchrone pour PostgreSQL (avec psycopg2)
SYNC_DATABASE_URL = os.getenv(
    "SYNC_DATABASE_URL",
    "postgresql+psycopg2://postgres:postgres@localhost:5432/network_ai"
)

def init_database():
    """Initialise toutes les tables avec un engine synchrone"""
    try:
        print("=" * 60)
        print("🚀 INITIALISATION DE LA BASE DE DONNÉES")
        print("=" * 60)
        print(f"🔌 Connexion à: {SYNC_DATABASE_URL}")
        print()
        
        # Créer l'engine synchrone
        engine = create_engine(SYNC_DATABASE_URL, echo=False)
        
        # Tester la connexion
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version()"))
            version = result.scalar()
            print(f"✅ Connecté à: {version}")
            print()
        
        # Créer toutes les tables
        print("📊 Création des tables...")
        Base.metadata.create_all(engine)
        print("✅ Toutes les tables ont été créées !")
        print()
        
        # Lister les tables créées
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
                ORDER BY table_name
            """))
            tables = [row[0] for row in result]
            print(f"📋 Tables existantes ({len(tables)}):")
            for table in tables:
                print(f"   - {table}")
            print()
        
        # Vérifier la table network_config
        with engine.connect() as conn:
            result = conn.execute(text("""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name = 'network_config'
                ORDER BY ordinal_position
            """))
            columns = result.fetchall()
            if columns:
                print("📋 Structure de la table network_config:")
                for col in columns:
                    print(f"   - {col[0]}: {col[1]}")
                print()
        
        # Compter les enregistrements
        with engine.connect() as conn:
            for table in ['network_config', 'devices', 'metric_history', 'alert_history', 'device_history']:
                try:
                    result = conn.execute(text(f"SELECT COUNT(*) FROM {table}"))
                    count = result.scalar()
                    print(f"📊 {table}: {count} enregistrement(s)")
                except:
                    pass
        
        engine.dispose()
        
        print()
        print("=" * 60)
        print("✅ BASE DE DONNÉES INITIALISÉE AVEC SUCCÈS !")
        print("=" * 60)
        return True
        
    except Exception as e:
        print()
        print("=" * 60)
        print("❌ ERREUR LORS DE L'INITIALISATION")
        print("=" * 60)
        print(f"❌ Erreur: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    init_database()