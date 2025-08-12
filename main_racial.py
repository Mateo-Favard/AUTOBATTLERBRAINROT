"""
Point d'entrée principal du système racial modulaire
Auto Battler avec architecture raciale complète
"""
import pygame
from core.engine_racial import RacialGameEngine
from core.registry.auto_loader import initialize_registry

if __name__ == "__main__":
    print("🏰 DÉMARRAGE AUTO BATTLER RACIAL MODULAIRE")
    print("=" * 50)
    
    # Initialiser tous les registres (unités, formations, races)
    initialize_registry()
    
    print("\n🎮 CONTRÔLES DU JEU:")
    print("-" * 30)
    print("R: Redémarrer la bataille")
    print("SPACE: Passer le décompte")
    print("Q/E: Changer stance Gauche/Droite")
    print("Z/C: Changer race Gauche/Droite")
    print("1/2/3: Toutes stances Agressif/Défensif/Équilibré")
    print("S: Afficher état du système")
    print("P: Aperçu de la prochaine bataille")
    print("ESC: Quitter")
    
    print("\n🎯 RACES ET FORMATIONS:")
    print("-" * 30)
    print("🔥 ORCS: Force brute, formations agressives")
    print("   • Horde Sauvage (Agressif)")
    print("   • Mur de Boucliers (Défensif)")
    print("   • Coin Brutal (Équilibré)")
    print("\n✨ ELFES: Agilité magique, tactiques sophistiquées")
    print("   • Escarmouche Mobile (Agressif)")
    print("   • Cercle Magique (Défensif)")
    print("   • Croissant Tactique (Équilibré)")
    
    print("\n🏗️ ARCHITECTURE MODULAIRE:")
    print("-" * 30)
    print("✅ Système de Registry automatique")
    print("✅ Races complètement séparées")
    print("✅ Formations spécialisées par race")
    print("✅ Modificateurs raciaux appliqués")
    print("✅ Extensibilité infinie")
    
    print("\n🚀 Lancement du moteur racial...")
    print("=" * 50)
    
    # Démarrer le moteur de jeu racial
    engine = RacialGameEngine()
    engine.run()
