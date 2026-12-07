# check_server.py
try:
    from app.main import app
    print("✅ Application importée avec succès")
    print(f"✅ Routes: {len(app.routes)} routes définies")
except Exception as e:
    print(f"❌ Erreur: {e}")
    import traceback
    traceback.print_exc()