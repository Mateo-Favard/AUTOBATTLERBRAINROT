"""
Script de test final avec gestion d'erreurs améliorée
"""
try:
    print("🧪 TEST FINAL DU SYSTÈME RACIAL")
    print("=" * 40)
    
    # Test imports
    from core.registry.auto_loader import initialize_registry
    from core.race_manager import RaceManager
    from core.enums import Kingdom, RaceType, RacialFormationType
    
    print("✅ Imports réussis")
    
    # Initialiser les registres
    print("\n🔄 Initialisation des registres...")
    initialize_registry()
    print("✅ Registres initialisés")
    
    # Vérifier les unités enregistrées
    from core.registry.unit_registry import UnitRegistry
    unit_types = UnitRegistry.get_registered_types()
    print(f"\n📋 Unités enregistrées: {[u.value for u in unit_types]}")
    
    # Tester Race Manager
    print("\n🎭 Test Race Manager...")
    RaceManager.get_system_status()
    print("✅ Race Manager fonctionnel")
    
    # Tester création d'armée Orcs
    print("\n🔥 Test création armée Orcs...")
    arena_bounds = (0, 0, 500, 500)
    orc_army = RaceManager.create_army_for_kingdom(
        Kingdom.LEFT, arena_bounds, RacialFormationType.AGGRESSIVE
    )
    print(f"✅ Armée Orc créée: {len(orc_army)} unités")
    
    # Tester création d'armée Elfes
    print("\n✨ Test création armée Elfes...")
    elf_army = RaceManager.create_army_for_kingdom(
        Kingdom.RIGHT, arena_bounds, RacialFormationType.DEFENSIVE
    )
    print(f"✅ Armée Elfe créée: {len(elf_army)} unités")
    
    print("\n🎉 TOUS LES TESTS RÉUSSIS !")
    print("🚀 Vous pouvez maintenant lancer: python main_racial.py")
    
except Exception as e:
    print(f"❌ Erreur: {e}")
    import traceback
    traceback.print_exc()
    
    print("\n🔧 Informations de debug:")
    try:
        from core.registry.unit_registry import UnitRegistry
        print(f"Unités enregistrées: {[u.value for u in UnitRegistry.get_registered_types()]}")
    except:
        print("Impossible d'accéder au registre d'unités")
