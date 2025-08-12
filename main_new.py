"""
Point d'entrée principal avec initialisation des registres
"""
import pygame
from core.engine import GameEngine
from core.registry.auto_loader import initialize_registry

if __name__ == "__main__":
    print("🚀 Démarrage Auto Battler Modulaire")
    
    # Initialiser tous les registres avant de démarrer le jeu
    initialize_registry()
    
    # Démarrer le moteur de jeu
    engine = GameEngine()
    engine.run()
