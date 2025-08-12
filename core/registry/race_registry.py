"""
Registry Pattern pour les races
Gestion centralisée et modulaire des races
"""
from typing import Dict, Type, List, Optional
from core.enums import RaceType, Kingdom, RacialFormationType
from races.race_base import RaceBase


class RaceRegistry:
    """Registre central pour toutes les races"""
    
    _races: Dict[RaceType, RaceBase] = {}
    _kingdom_races: Dict[Kingdom, RaceType] = {
        Kingdom.LEFT: RaceType.ORC,   # Par défaut: Orcs à gauche
        Kingdom.RIGHT: RaceType.ELF   # Par défaut: Elfes à droite
    }
    
    @classmethod
    def register_race(cls, race_instance: RaceBase):
        """Enregistrer une instance de race"""
        cls._races[race_instance.race_type] = race_instance
        print(f"✅ Race enregistrée: {race_instance.race_type.value} -> {race_instance.name}")
    
    @classmethod
    def get_race(cls, race_type: RaceType) -> Optional[RaceBase]:
        """Récupérer une race par son type"""
        return cls._races.get(race_type)
    
    @classmethod
    def get_race_for_kingdom(cls, kingdom: Kingdom) -> Optional[RaceBase]:
        """Récupérer la race assignée à un royaume"""
        race_type = cls._kingdom_races.get(kingdom)
        if race_type:
            return cls.get_race(race_type)
        return None
    
    @classmethod
    def set_kingdom_race(cls, kingdom: Kingdom, race_type: RaceType):
        """Assigner une race à un royaume"""
        if race_type in cls._races:
            cls._kingdom_races[kingdom] = race_type
            race = cls._races[race_type]
            print(f"🎯 Royaume {kingdom.value} assigné à la race {race.name}")
        else:
            print(f"❌ Race {race_type.value} non enregistrée")
    
    @classmethod
    def get_available_races(cls) -> List[RaceType]:
        """Retourne la liste des races disponibles"""
        return list(cls._races.keys())
    
    @classmethod
    def get_kingdom_assignments(cls) -> Dict[Kingdom, RaceType]:
        """Retourne les assignations royaume->race"""
        return cls._kingdom_races.copy()
    
    @classmethod
    def get_race_info(cls, race_type: RaceType) -> Optional[Dict]:
        """Retourne les informations complètes d'une race"""
        race = cls.get_race(race_type)
        return race.get_race_info() if race else None
    
    @classmethod
    def get_system_status(cls):
        """Affiche l'état du système racial"""
        print("=" * 60)
        print("🏰 ÉTAT DU SYSTÈME RACIAL")
        print("=" * 60)
        
        print(f"🎭 Races enregistrées ({len(cls._races)}):")
        for race_type, race in cls._races.items():
            print(f"   - {race_type.value}: {race.name}")
            print(f"     Formations: {len(race.available_formations)}")
            print(f"     Compositions: {len(race.army_compositions)}")
        
        print(f"\n👑 Assignations des royaumes:")
        for kingdom, race_type in cls._kingdom_races.items():
            race = cls._races.get(race_type)
            race_name = race.name if race else "INCONNUE"
            print(f"   - {kingdom.value}: {race_type.value} ({race_name})")
        
        print("=" * 60)
    
    @classmethod
    def clear_registry(cls):
        """Vider le registre (pour les tests)"""
        cls._races.clear()


def register_race(race_type: RaceType):
    """Décorateur pour l'auto-enregistrement des races"""
    def decorator(race_class):
        race_instance = race_class(race_type)
        RaceRegistry.register_race(race_instance)
        return race_class
    return decorator
