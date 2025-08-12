"""
Script de test rapide pour vérifier le système racial
"""
try:
    print("🧪 Test du système racial...")
    
    # Test imports
    from core.registry.auto_loader import initialize_registry
    from core.race_manager import RaceManager
    from core.enums import Kingdom, RaceType, RacialFormationType
    
    print("✅ Imports réussis")
    
    # Initialiser les registres
    initialize_registry()
    print("✅ Registres initialisés")
    
    # Tester Race Manager
    RaceManager.get_system_status()
    print("✅ Race Manager fonctionnel")
    
    # Tester création d'armée
    arena_bounds = (0, 0, 500, 500)
    army = RaceManager.create_army_for_kingdom(
        Kingdom.LEFT, arena_bounds, RacialFormationType.AGGRESSIVE
    )
    print(f"✅ Armée créée: {len(army)} unités")
    
    print("\n🎉 TOUS LES TESTS RÉUSSIS !")
    print("Vous pouvez maintenant lancer: python main_racial.py")
    
except Exception as e:
    print(f"❌ Erreur: {e}")
    import traceback
    traceback.print_exc()
