from enum import Enum

class Kingdom(Enum):
    LEFT = "LEFT"
    RIGHT = "RIGHT"

class RaceType(Enum):
    """Types de races disponibles"""
    ORC = "ORC"
    ELF = "ELF"
    HUMAN = "HUMAN"        # Future extension
    DWARF = "DWARF"        # Future extension
    MAGMA = "MAGMA"      # Future extension

class UnitType(Enum):
    # Unités communes
    WARRIOR = "WARRIOR"
    ARCHER = "ARCHER"
    ASSASSIN = "ASSASSIN"
    
    # Unités spécifiques Orcs
    ORC_WARRIOR = "ORC_WARRIOR"
    ORC_BERSERKER = "ORC_BERSERKER"  # Ex-Assassin Orc
    ORC_WARLORD = "ORC_WARLORD"
    
    # Unités spécifiques Elfes
    ELF_RANGER = "ELF_RANGER"        # Ex-Assassin Elfe
    ELF_HEALER = "ELF_HEALER"
    
    # Unités spécifiques Nains
    DWARF_GUARDIAN = "DWARF_GUARDIAN"      # Guerrier avec bouclier
    DWARF_BALLISTA = "DWARF_BALLISTA"      # Baliste immobile
    DWARF_CROSSBOWMAN = "DWARF_CROSSBOWMAN" # Arbalétrier
    
    # Unités spécifiques Humains
    HUMAN_PALADIN = "HUMAN_PALADIN"         # Paladin avec aura de bouclier

    MAGMA_WARRIOR = "MAGMA_WARRIOR"     # Guerrier avec DoT
    MAGMA_ASSASSIN = "MAGMA_ASSASSIN"   # Assassin Cendré
    MAGMA_SHAMAN = "MAGMA_SHAMAN" 
    
    # Legacy (pour compatibilité)
    WARLORD = "WARLORD"
    HEALER = "HEALER"
    
class BattleState(Enum):
    COUNTDOWN = "COUNTDOWN"      # Décompte de 3 secondes
    FIGHTING = "FIGHTING"        # Combat en cours
    ENDED = "ENDED"             # Combat terminé
    TRANSITIONING = "TRANSITIONING"

class FormationType(Enum):
    """Types de formations disponibles"""
    # Formations génériques
    LINES = "LINES"           # Formation en lignes horizontales
    GRID = "GRID"             # Formation en grille militaire
    TRIANGLE = "TRIANGLE"     # Formation en triangle/V
    WEDGE = "WEDGE"           # Formation en coin d'attaque
    CIRCLE = "CIRCLE"         # Formation défensive en cercle
    
    # Formations spécifiques Orcs
    ORC_HORDE = "ORC_HORDE"         # Horde sauvage
    ORC_WALL = "ORC_WALL"           # Mur de boucliers
    ORC_WEDGE = "ORC_WEDGE"         # Coin brutal
    
    # Formations spécifiques Elfes
    ELF_CRESCENT = "ELF_CRESCENT"   # Croissant tactique
    ELF_CIRCLE = "ELF_CIRCLE"       # Cercle magique
    ELF_SKIRMISH = "ELF_SKIRMISH"   # Escarmouche mobile
    
    # Formations spécifiques Nains
    DWARF_FORTRESS = "DWARF_FORTRESS"   # Forteresse défensive
    DWARF_PHALANX = "DWARF_PHALANX"     # Phalange blindée
    DWARF_BASTION = "DWARF_BASTION"     # Bastion équilibré
    
    # Formations spécifiques Humains
    HUMAN_PHALANX = "HUMAN_PHALANX"     # Phalange offensive
    HUMAN_SHIELD_WALL = "HUMAN_SHIELD_WALL"  # Mur de boucliers
    HUMAN_FORMATION = "HUMAN_FORMATION"      # Formation équilibrée

    MAGMA_EMBER_LINE = "MAGMA_EMBER_LINE"           # Ligne de Braises
    MAGMA_LAVA_RUSH = "MAGMA_LAVA_RUSH"            # Ruée de Lave
    MAGMA_INCANDESCENT = "MAGMA_INCANDESCENT"

class RacialFormationType(Enum):
    """Types de formations par stance tactique"""
    AGGRESSIVE = "AGGRESSIVE"    # Formation offensive
    DEFENSIVE = "DEFENSIVE"      # Formation défensive
    BALANCED = "BALANCED"        # Formation équilibrée
