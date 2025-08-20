"""
Script de debug pour vérifier l'enregistrement des unités Magma
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.registry.auto_loader import initialize_registry
from core.registry.unit_registry import UnitRegistry
from core.enums import UnitType

def debug_magma_units():
    print("=" * 60)
    print("DEBUG UNITÉS MAGMA")
    print("=" * 60)
    
    # Initialiser le système
    print("\n1. Initialisation du système...")
    initialize_registry()
    
    # Vérifier les types d'unités enregistrés
    print("\n2. Types d'unités enregistrés:")
    registered = UnitRegistry.get_registered_types()
    for unit_type in registered:
        print(f"   - {unit_type}")
    
    # Vérifier spécifiquement les unités Magma
    print("\n3. Vérification des unités Magma:")
    magma_types = [UnitType.MAGMA_WARRIOR, UnitType.MAGMA_ASSASSIN, UnitType.MAGMA_SHAMAN]
    
    for unit_type in magma_types:
        unit_class = UnitRegistry.get_unit_class(unit_type)
        if unit_class:
            print(f"   ✅ {unit_type.value}: {unit_class.__name__}")
        else:
            print(f"   ❌ {unit_type.value}: NON ENREGISTRÉ")
    
    # Tester la création d'une unité
    print("\n4. Test de création d'unité:")
    from core.utils import Vector2
    from core.enums import Kingdom
    
    try:
        test_unit = UnitRegistry.create_unit(
            UnitType.MAGMA_WARRIOR,
            Vector2(100, 100),
            Kingdom.LEFT
        )
        if test_unit:
            print(f"   ✅ Unité créée: {test_unit.__class__.__name__}")
        else:
            print("   ❌ Échec de création")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    debug_magma_units()
