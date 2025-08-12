"""
Script de démonstration du système modulaire
Montre comment ajouter facilement de nouvelles unités et formations
"""
import pygame
from core.engine_new import GameEngine
from core.registry.auto_loader import initialize_registry
from core.builder_new import UnitBuilder
from core.enums import FormationType

def demo_system():
    """Démonstration des capacités du système modulaire"""
    print("🎮 DÉMONSTRATION AUTO BATTLER MODULAIRE")
    print("=" * 50)
    
    # Initialiser tous les registres
    initialize_registry()
    
    print("\n🎯 DÉMONSTRATION DES FORMATIONS")
    print("-" * 30)
    
    # Tester toutes les formations disponibles
    formations = UnitBuilder.get_available_formations()
    for i, formation in enumerate(formations, 1):
        UnitBuilder.set_formation(formation)
        strategy = UnitBuilder.get_current_formation_name()
        description = UnitBuilder.get_current_formation_description()
        print(f"{i}. {strategy}")
        print(f"   {description}")
    
    print("\n🎮 LANCEMENT DU JEU")
    print("-" * 30)
    print("Contrôles disponibles:")
    print("- R: Redémarrer la bataille")
    print("- SPACE: Passer le décompte")
    print("- TAB: Formation suivante")
    print("- 1-4: Sélectionner formation directement")
    print("- S: Afficher l'état du système")
    print("- ESC: Quitter")
    
    # Démarrer le moteur de jeu
    engine = GameEngine()
    engine.run()

if __name__ == "__main__":
    demo_system()
