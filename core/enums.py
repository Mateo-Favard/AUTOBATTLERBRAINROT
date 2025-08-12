from enum import Enum

class Kingdom(Enum):
    LEFT = "LEFT"
    RIGHT = "RIGHT"

class UnitType(Enum):
    WARRIOR = "WARRIOR"
    ARCHER = "ARCHER"
    ASSASSIN = "ASSASSIN"
    WARLORD = "WARLORD"
    HEALER = "HEALER"
    
class BattleState(Enum):
    COUNTDOWN = "COUNTDOWN"      # Décompte de 3 secondes
    FIGHTING = "FIGHTING"        # Combat en cours
    ENDED = "ENDED"             # Combat terminé
    TRANSITIONING = "TRANSITIONING"

class FormationType(Enum):
    """Types de formations disponibles"""
    LINES = "LINES"           # Formation en lignes horizontales
    GRID = "GRID"             # Formation en grille militaire
    TRIANGLE = "TRIANGLE"     # Formation en triangle/V
    WEDGE = "WEDGE"           # Formation en coin d'attaque
    CIRCLE = "CIRCLE"         # Formation défensive en cercle
