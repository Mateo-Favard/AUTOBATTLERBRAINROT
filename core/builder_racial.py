"""
Builder racial - Interface unifiée utilisant le Race Manager
Remplace l'ancien système par l'architecture raciale modulaire
"""
from typing import List, Tuple
from core.enums import Kingdom, RacialFormationType
from core.race_manager import RaceManager


class RacialUnitBuilder:
    """Builder unifié utilisant le système racial modulaire"""
    
    # Configuration actuelle des stances par royaume
    _kingdom_stances = {
        Kingdom.LEFT: RacialFormationType.BALANCED,
        Kingdom.RIGHT: RacialFormationType.BALANCED
    }
    
    @staticmethod
    def create_army(kingdom: Kingdom, arena_bounds: Tuple[float, float, float, float]) -> List:
        """
        Crée une armée pour un royaume en utilisant le système racial
        
        Args:
            kingdom: Royaume (LEFT ou RIGHT)
            arena_bounds: Limites de l'arène
        
        Returns:
            Liste des unités créées avec modificateurs raciaux appliqués
        """
        stance = RacialUnitBuilder._kingdom_stances.get(kingdom, RacialFormationType.BALANCED)
        return RaceManager.create_army_for_kingdom(kingdom, arena_bounds, stance)
    
    @staticmethod
    def set_kingdom_stance(kingdom: Kingdom, stance: RacialFormationType):
        """Change la stance tactique d'un royaume"""
        RacialUnitBuilder._kingdom_stances[kingdom] = stance
        race_type = RaceManager.get_kingdom_race(kingdom)
        if race_type:
            race_name = RaceManager.get_race_info(race_type)["name"]
            print(f"🎯 {race_name} ({kingdom.value}) adopte la stance {stance.value}")
    
    @staticmethod
    def get_kingdom_stance(kingdom: Kingdom) -> RacialFormationType:
        """Retourne la stance actuelle d'un royaume"""
        return RacialUnitBuilder._kingdom_stances.get(kingdom, RacialFormationType.BALANCED)
    
    @staticmethod
    def cycle_kingdom_stance(kingdom: Kingdom) -> RacialFormationType:
        """Fait défiler les stances pour un royaume"""
        stances = list(RacialFormationType)
        current_stance = RacialUnitBuilder.get_kingdom_stance(kingdom)
        
        current_idx = stances.index(current_stance)
        next_stance = stances[(current_idx + 1) % len(stances)]
        
        RacialUnitBuilder.set_kingdom_stance(kingdom, next_stance)
        return next_stance
    
    @staticmethod
    def get_battle_preview():
        """Affiche un aperçu de la prochaine bataille"""
        left_stance = RacialUnitBuilder.get_kingdom_stance(Kingdom.LEFT)
        right_stance = RacialUnitBuilder.get_kingdom_stance(Kingdom.RIGHT)
        
        RaceManager.battle_preview(left_stance, right_stance)
    
    @staticmethod
    def get_system_status():
        """Affiche l'état complet du système"""
        print("🏰 ÉTAT DU BUILDER RACIAL")
        print("-" * 40)
        
        for kingdom in Kingdom:
            race_type = RaceManager.get_kingdom_race(kingdom)
            stance = RacialUnitBuilder.get_kingdom_stance(kingdom)
            
            if race_type:
                race_info = RaceManager.get_race_info(race_type)
                print(f"{kingdom.value}: {race_info['name']} ({stance.value})")
            else:
                print(f"{kingdom.value}: Aucune race assignée")
        
        print("-" * 40)
        RaceManager.get_system_status()
    
    # Méthodes de compatibilité avec l'ancien système
    @staticmethod
    def set_formation(formation_type):
        """Compatibilité: change la stance basée sur le type de formation"""
        # Mapping approximatif formation -> stance
        if "HORDE" in formation_type.value or "SKIRMISH" in formation_type.value:
            stance = RacialFormationType.AGGRESSIVE
        elif "WALL" in formation_type.value or "CIRCLE" in formation_type.value:
            stance = RacialFormationType.DEFENSIVE
        else:
            stance = RacialFormationType.BALANCED
        
        # Appliquer à tous les royaumes
        for kingdom in Kingdom:
            RacialUnitBuilder.set_kingdom_stance(kingdom, stance)
    
    @staticmethod
    def get_current_formation_name() -> str:
        """Compatibilité: retourne les informations des formations actuelles"""
        left_race = RaceManager.get_kingdom_race(Kingdom.LEFT)
        left_stance = RacialUnitBuilder.get_kingdom_stance(Kingdom.LEFT)
        
        if left_race:
            left_info = RaceManager.get_stance_info(left_race, left_stance)
            return f"{left_info['formation']} vs ..."
        
        return "Formation Inconnue"
    
    @staticmethod
    def get_available_formations():
        """Compatibilité: retourne les stances disponibles"""
        return list(RacialFormationType)


# Interface de compatibilité pour l'ancien système
class UnitBuilder:
    """Alias pour compatibilité avec l'ancien code"""
    
    @staticmethod
    def create_army(kingdom: Kingdom, arena_bounds: Tuple[float, float, float, float]) -> List:
        return RacialUnitBuilder.create_army(kingdom, arena_bounds)
    
    @staticmethod
    def set_formation(formation_type):
        return RacialUnitBuilder.set_formation(formation_type)
    
    @staticmethod
    def get_current_formation_name() -> str:
        return RacialUnitBuilder.get_current_formation_name()
    
    @staticmethod
    def get_available_formations():
        return RacialUnitBuilder.get_available_formations()
    
    @staticmethod
    def get_system_status():
        return RacialUnitBuilder.get_system_status()
