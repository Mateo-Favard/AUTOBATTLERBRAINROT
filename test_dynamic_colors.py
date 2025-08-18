"""
Test pour vérifier que les couleurs et noms des unités changent selon la race
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.registry.auto_loader import initialize_registry
from core.race_manager import RaceManager
from core.enums import Kingdom, RaceType
from core.utils import Vector2
from units.common import Warrior

def test_dynamic_colors():
    print("=" * 60)
    print("TEST DES COULEURS DYNAMIQUES")
    print("=" * 60)
    
    # Initialiser le système
    initialize_registry()
    
    print("\n📊 Test de changement de race et couleurs:")
    print("-" * 40)
    
    # Position de test
    test_pos = Vector2(100, 100)
    
    # Tester chaque race
    for race_type in [RaceType.ORC, RaceType.ELF, RaceType.DWARF]:
        # Assigner la race au royaume LEFT
        RaceManager.set_kingdom_race(Kingdom.LEFT, race_type)
        
        # Créer une unité
        unit = Warrior(test_pos, Kingdom.LEFT, "WARRIOR")
        
        # Obtenir les infos de la race
        race_info = RaceManager.get_race_info(race_type)
        
        print(f"\n🎭 Race: {race_info.get('name', 'Inconnu')}")
        print(f"   Couleur de la race: {race_info.get('color', [])}")
        print(f"   Couleur de l'unité: {unit.color}")
        print(f"   HP de l'unité: {unit.hp}/{unit.max_hp}")
        print(f"   Dégâts: {unit.damage}")
        print(f"   Vitesse: {unit.dash_speed}")
        
        # Vérifier que la couleur correspond
        race_color = tuple(race_info.get('color', [255, 255, 255]))
        if unit.color == race_color:
            print("   ✅ Couleur correcte!")
        else:
            print(f"   ❌ Couleur incorrecte! Attendu: {race_color}, Obtenu: {unit.color}")
    
    print("\n" + "=" * 60)
    print("✅ Test terminé")

if __name__ == "__main__":
    test_dynamic_colors()
