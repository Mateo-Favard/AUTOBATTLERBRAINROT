"""
Script de nettoyage - suppression du dossier units obsolète
"""
import shutil
import os

try:
    units_path = "units"
    if os.path.exists(units_path):
        shutil.rmtree(units_path)
        print("✅ Dossier 'units' supprimé avec succès")
        print("🎯 Le système utilise maintenant uniquement les races modulaires")
    else:
        print("ℹ️ Dossier 'units' déjà absent")
        
except Exception as e:
    print(f"❌ Erreur lors de la suppression: {e}")
