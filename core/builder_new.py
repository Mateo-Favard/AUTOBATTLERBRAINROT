"""
UnitBuilder refactorisé pour utiliser le système de Registry + Formation Factory
Plus de hardcoding, système 100% modulaire et extensible
"""
import random
from typing import List, Tuple, Dict
from core.enums import Kingdom, UnitType, FormationType
from core.utils import Vector2, load_stats
from core.registry.unit_registry import UnitRegistry
from core.formations.formation_registry import FormationRegistry


class UnitBuilder:
    """Builder modulaire utilisant Registry Pattern et Formation Factory"""
    
    # Configuration actuelle (peut être changée dynamiquement)
    _current_formation: FormationType = FormationType.WEDGE
    
    @staticmethod
    def create_army(kingdom: Kingdom, arena_bounds: Tuple[float, float, float, float]) -> List:
        """
        Crée une armée complète en utilisant:
        1. Le registre d'unités pour la création
        2. Le registre de formations pour le positionnement
        """
        stats = load_stats()
        base_composition = stats["army_composition"]
        
        # Adaptation de la composition selon le royaume
        composition = UnitBuilder._adapt_composition_for_kingdom(base_composition, kingdom)
        
        # Utiliser le Formation Registry pour calculer les positions
        formation_strategy = FormationRegistry.get_formation(UnitBuilder._current_formation)
        unit_positions = formation_strategy.calculate_positions(composition, kingdom, arena_bounds)
        
        # Créer les unités via le Unit Registry
        units = []
        for pos, unit_type in unit_positions:
            try:
                unit = UnitRegistry.create_unit(unit_type, pos, kingdom)
                if unit:
                    units.append(unit)
            except ValueError as e:
                print(f"⚠️ Erreur création unité {unit_type}: {e}")
        
        print(f"🏗️ Armée {kingdom.value} créée: {len(units)} unités en formation {formation_strategy.get_name()}")
        return units
    
    @staticmethod
    def _adapt_composition_for_kingdom(base_composition: Dict[str, int], kingdom: Kingdom) -> Dict[str, int]:
        """Adapte la composition d'armée selon les spécialités du royaume"""
        composition = base_composition.copy()
        
        if kingdom == Kingdom.LEFT:  # Orcs - spécialisés Warlords
            composition["WARLORD"] = composition.get("WARLORD", 1)
            composition.pop("HEALER", None)  # Orcs n'ont pas de healers
        else:  # Elfes - spécialisés Healers
            composition["HEALER"] = composition.get("HEALER", 1)
            composition.pop("WARLORD", None)  # Elfes n'ont pas de warlords
        
        return composition
    
    @staticmethod
    def set_formation(formation_type: FormationType):
        """Change la formation utilisée pour toutes les prochaines batailles"""
        if FormationRegistry.get_formation(formation_type):
            UnitBuilder._current_formation = formation_type
            FormationRegistry.set_default_formation(formation_type)
            formation_strategy = FormationRegistry.get_formation(formation_type)
            print(f"🎯 Formation changée: {formation_strategy.get_name()}")
        else:
            print(f"❌ Formation {formation_type.value} non disponible")
    
    @staticmethod
    def get_current_formation_name() -> str:
        """Retourne le nom de la formation actuelle"""
        formation_strategy = FormationRegistry.get_formation(UnitBuilder._current_formation)
        return formation_strategy.get_name()
    
    @staticmethod
    def get_current_formation_description() -> str:
        """Retourne la description de la formation actuelle"""
        formation_strategy = FormationRegistry.get_formation(UnitBuilder._current_formation)
        return formation_strategy.get_description()
    
    @staticmethod
    def get_available_formations() -> List[FormationType]:
        """Retourne la liste des formations disponibles"""
        return FormationRegistry.get_available_formations()
    
    @staticmethod
    def get_registered_unit_types() -> List[UnitType]:
        """Retourne la liste des types d'unités enregistrés"""
        return UnitRegistry.get_registered_types()
    
    @staticmethod
    def create_custom_army(kingdom: Kingdom, custom_composition: Dict[str, int], 
                          arena_bounds: Tuple[float, float, float, float],
                          formation_type: FormationType = None) -> List:
        """
        Crée une armée avec une composition et formation personnalisées
        Utile pour tester de nouvelles unités ou équilibrages
        """
        if formation_type is None:
            formation_type = UnitBuilder._current_formation
        
        formation_strategy = FormationRegistry.get_formation(formation_type)
        unit_positions = formation_strategy.calculate_positions(custom_composition, kingdom, arena_bounds)
        
        units = []
        for pos, unit_type in unit_positions:
            try:
                unit = UnitRegistry.create_unit(unit_type, pos, kingdom)
                if unit:
                    units.append(unit)
            except ValueError as e:
                print(f"⚠️ Erreur création unité personnalisée {unit_type}: {e}")
        
        print(f"🛠️ Armée personnalisée {kingdom.value} créée: {len(units)} unités")
        return units
    
    @staticmethod
    def get_system_status():
        """Affiche l'état du système pour debug"""
        print("=" * 50)
        print("📊 ÉTAT DU SYSTÈME MODULAIRE")
        print("=" * 50)
        
        # Registre d'unités
        unit_types = UnitRegistry.get_registered_types()
        print(f"🔧 Unités enregistrées ({len(unit_types)}):")
        for unit_type in unit_types:
            print(f"   - {unit_type.value}")
        
        # Registre de formations
        formation_types = FormationRegistry.get_available_formations()
        print(f"\n🎯 Formations disponibles ({len(formation_types)}):")
        for formation_type in formation_types:
            strategy = FormationRegistry.get_formation(formation_type)
            print(f"   - {formation_type.value}: {strategy.get_name()}")
        
        # Formation actuelle
        current_strategy = FormationRegistry.get_formation(UnitBuilder._current_formation)
        print(f"\n⚡ Formation actuelle: {current_strategy.get_name()}")
        print(f"   Description: {current_strategy.get_description()}")
        
        print("=" * 50)


# Fonction helper pour compatibilité avec l'ancien système
def create_unit(pos: Vector2, kingdom: Kingdom, unit_type: UnitType):
    """
    Factory method legacy pour compatibilité
    Redirige vers le nouveau système de registry
    """
    return UnitRegistry.create_unit(unit_type, pos, kingdom)
