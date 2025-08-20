"""
Auto-loader pour tous les modules avec registry
Garantit que toutes les classes sont enregistrées automatiquement
"""

def load_all_units():
    """Import automatique de toutes les unités pour déclencher l'enregistrement"""
    
    # Import des unités communes
    from units.common import Warrior, Archer, Assassin
    
    # Import des unités spéciales legacy
    
    # Import des unités raciales spécialisées
    from races.orcs.units import orc_warrior, orc_berserker, orc_warlord_racial
    from races.elves.units import elf_ranger, elf_healer_racial
    from races.dwarfs.units import dwarf_guardian, dwarf_ballista, dwarf_crossbowman
    from races.humans.units import human_paladin
    from races.magma_tribe.units import magma_assassin,magma_chaman,magma_warrior
    # Import des unités Magma - forcer le chargement des modules
    try:
        import races.magma_tribe.units.magma_warrior
        import races.magma_tribe.units.magma_assassin
        import races.magma_tribe.units.magma_chaman
        print("🔥 Unités Magma chargées")
    except Exception as e:
        print(f"❌ Erreur lors du chargement des unités Magma: {e}")
    print("🔄 Toutes les unités ont été chargées et enregistrées")


def load_all_formations():
    """Import automatique de toutes les formations"""
    
    # Import des formations génériques
    from core.formations import formation_strategies
    
    # Import des formations raciales spécialisées
    from races.orcs.formations import orc_formations
    from races.elves.formations import elf_formations
    from races.dwarfs.formations import dwarf_formations
    from races.humans.formations import human_formations
    from races.magma_tribe.formations import magma_formation
    
    print("🔄 Toutes les formations ont été chargées et enregistrées")


def load_all_races():
    """Import automatique de toutes les races"""
    
    # Import des races pour déclencher l'enregistrement
    from races.orcs import orc_race
    from races.elves import elf_race
    from races.dwarfs import dwarf_race
    from races.humans import human_race
    from races.magma_tribe import magma_tribe_race
    print("🔄 Toutes les races ont été chargées et enregistrées")


def initialize_registry():
    """Initialise tous les registres du jeu"""
    print("🚀 Initialisation des registres...")
    
    # IMPORTANT : Charger les configurations d'abord
    from core.config_manager import ConfigManager
    ConfigManager.load_all_configs()
    
    load_all_units()
    load_all_formations()
    load_all_races()
    
    # Vérifier l'état des registres
    from core.registry.unit_registry import UnitRegistry
    from core.formations.formation_registry import FormationRegistry
    from core.registry.race_registry import RaceRegistry
    
    print(f"✅ Unités enregistrées: {len(UnitRegistry.get_registered_types())}")
    print(f"✅ Formations enregistrées: {len(FormationRegistry.get_available_formations())}")
    print(f"✅ Races enregistrées: {len(RaceRegistry.get_available_races())}")
    
    # Afficher les races assignées aux royaumes
    assignments = RaceRegistry.get_kingdom_assignments()
    print("\n👑 Assignations des royaumes:")
    for kingdom, race_type in assignments.items():
        race = RaceRegistry.get_race(race_type)
        if race:
            print(f"   {kingdom.value}: {race.name} (couleur: {race.color})")
    
    print("\n🎮 Système de registre racial initialisé avec succès!")
