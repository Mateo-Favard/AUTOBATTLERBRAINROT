"""
Race Manager - Gestionnaire centralisé du système racial
Interface unifiée pour la gestion des races et armées
"""
from typing import List, Dict, Optional, Tuple
from core.enums import Kingdom, RaceType, RacialFormationType, FormationType, UnitType
from core.utils import Vector2
from core.registry.race_registry import RaceRegistry
from core.registry.unit_registry import UnitRegistry
from core.formations.formation_registry import FormationRegistry


class RaceManager:
    """Gestionnaire centralisé du système racial modulaire"""
    
    @staticmethod
    def create_army_for_kingdom(kingdom: Kingdom, arena_bounds: Tuple[float, float, float, float],
                               stance: RacialFormationType = RacialFormationType.BALANCED) -> List:
        """
        Crée une armée pour un royaume en utilisant sa race assignée
        
        Args:
            kingdom: Royaume pour lequel créer l'armée
            arena_bounds: Limites de l'arène
            stance: Stance tactique (aggressive, defensive, balanced)
        
        Returns:
            Liste des unités créées
        """
        # Récupérer la race du royaume
        race = RaceRegistry.get_race_for_kingdom(kingdom)
        if not race:
            print(f"❌ Aucune race assignée au royaume {kingdom.value}")
            return []
        
        # Obtenir la composition d'armée pour cette stance
        composition = race.get_composition_for_stance(stance)
        
        # Obtenir la formation correspondante
        formation_type = race.get_formation_for_stance(stance)
        formation_strategy = FormationRegistry.get_formation(formation_type)
        
        # Calculer les positions
        unit_positions = formation_strategy.calculate_positions(composition, kingdom, arena_bounds)
        
        # Créer les unités via le registre
        units = []
        for pos, unit_type in unit_positions:
            try:
                unit = UnitRegistry.create_unit(unit_type, pos, kingdom)
                if unit:
                    units.append(unit)
                    
                    # Appliquer modificateurs raciaux
                    RaceManager._apply_racial_modifiers(unit, race)
                    
            except ValueError as e:
                print(f"⚠️ Erreur création unité {unit_type}: {e}")
        
        race_name = race.name
        formation_name = formation_strategy.get_name()
        print(f"🏗️ Armée {race_name} créée: {len(units)} unités en {formation_name} ({stance.value})")
        
        return units
    
    @staticmethod
    def _apply_racial_modifiers(unit, race):
        """Applique les modificateurs raciaux à une unité"""
        base_stats = {
            "max_hp": unit.max_hp,
            "damage": unit.damage,
            "dash_speed": unit.dash_speed,
            "attack_cooldown_max": unit.attack_cooldown_max,
            "movement_cooldown_max": unit.movement_cooldown_max,
            "attack_range": unit.attack_range
        }
        
        # Appliquer modificateurs
        modified_stats = race.apply_racial_modifiers(base_stats, unit.unit_type)
        
        # Mettre à jour les stats de l'unité
        for stat_name, new_value in modified_stats.items():
            if hasattr(unit, stat_name):
                setattr(unit, stat_name, int(new_value) if stat_name != "dash_speed" else new_value)
        
        # Recalculer HP max si modifié
        if unit.max_hp != base_stats["max_hp"]:
            hp_ratio = unit.hp / base_stats["max_hp"]
            unit.hp = int(unit.max_hp * hp_ratio)
    
    @staticmethod
    def set_kingdom_race(kingdom: Kingdom, race_type: RaceType):
        """Assigne une race à un royaume"""
        RaceRegistry.set_kingdom_race(kingdom, race_type)
    
    @staticmethod
    def get_kingdom_race(kingdom: Kingdom) -> Optional[RaceType]:
        """Retourne le type de race d'un royaume"""
        assignments = RaceRegistry.get_kingdom_assignments()
        return assignments.get(kingdom)
    
    @staticmethod
    def get_available_races() -> List[RaceType]:
        """Retourne les races disponibles"""
        return RaceRegistry.get_available_races()
    
    @staticmethod
    def get_race_formations(race_type: RaceType) -> List[FormationType]:
        """Retourne les formations disponibles pour une race"""
        race = RaceRegistry.get_race(race_type)
        return race.available_formations if race else []
    
    @staticmethod
    def get_race_compositions(race_type: RaceType) -> Dict[str, Dict[str, int]]:
        """Retourne les compositions d'armée d'une race"""
        race = RaceRegistry.get_race(race_type)
        return race.army_compositions if race else {}
    
    @staticmethod
    def create_custom_army(kingdom: Kingdom, race_type: RaceType, 
                          composition: Dict[str, int], formation_type: FormationType,
                          arena_bounds: Tuple[float, float, float, float]) -> List:
        """
        Crée une armée personnalisée
        
        Args:
            kingdom: Royaume
            race_type: Type de race
            composition: Composition personnalisée {"UNIT_TYPE": count}
            formation_type: Formation à utiliser
            arena_bounds: Limites de l'arène
        
        Returns:
            Liste des unités créées
        """
        race = RaceRegistry.get_race(race_type)
        if not race:
            print(f"❌ Race {race_type.value} non trouvée")
            return []
        
        formation_strategy = FormationRegistry.get_formation(formation_type)
        unit_positions = formation_strategy.calculate_positions(composition, kingdom, arena_bounds)
        
        units = []
        for pos, unit_type in unit_positions:
            try:
                unit = UnitRegistry.create_unit(unit_type, pos, kingdom)
                if unit:
                    units.append(unit)
                    RaceManager._apply_racial_modifiers(unit, race)
            except ValueError as e:
                print(f"⚠️ Erreur création unité personnalisée {unit_type}: {e}")
        
        print(f"🛠️ Armée personnalisée créée: {len(units)} unités")
        return units
    
    @staticmethod
    def get_race_info(race_type: RaceType) -> Optional[Dict]:
        """Retourne les informations complètes d'une race"""
        return RaceRegistry.get_race_info(race_type)
    
    @staticmethod
    def get_system_status():
        """Affiche l'état complet du système racial"""
        print("=" * 70)
        print("🏰 ÉTAT COMPLET DU SYSTÈME RACIAL MODULAIRE")
        print("=" * 70)
        
        # État des registres
        RaceRegistry.get_system_status()
        
        print(f"\n🎭 DÉTAILS DES RACES:")
        for race_type in RaceRegistry.get_available_races():
            race = RaceRegistry.get_race(race_type)
            if race:
                print(f"\n📋 {race.name} ({race_type.value}):")
                print(f"   Description: {race.description}")
                print(f"   Formations: {len(race.available_formations)}")
                for stance in RacialFormationType:
                    formation = race.get_formation_for_stance(stance)
                    composition = race.get_composition_for_stance(stance)
                    print(f"   {stance.value}: {formation.value} avec {sum(composition.values())} unités")
        
        print("=" * 70)
    
    @staticmethod
    def cycle_kingdom_race(kingdom: Kingdom) -> RaceType:
        """Fait défiler les races pour un royaume"""
        available_races = RaceManager.get_available_races()
        if not available_races:
            return None
        
        current_race = RaceManager.get_kingdom_race(kingdom)
        
        if current_race and current_race in available_races:
            current_idx = available_races.index(current_race)
            next_race = available_races[(current_idx + 1) % len(available_races)]
        else:
            next_race = available_races[0]
        
        RaceManager.set_kingdom_race(kingdom, next_race)
        return next_race
    
    @staticmethod
    def get_stance_info(race_type: RaceType, stance: RacialFormationType) -> Dict:
        """Retourne les informations d'une stance pour une race"""
        race = RaceRegistry.get_race(race_type)
        if not race:
            return {}
        
        formation_type = race.get_formation_for_stance(stance)
        composition = race.get_composition_for_stance(stance)
        formation_strategy = FormationRegistry.get_formation(formation_type)
        
        return {
            "race": race.name,
            "stance": stance.value,
            "formation": formation_strategy.get_name(),
            "formation_description": formation_strategy.get_description(),
            "composition": composition,
            "total_units": sum(composition.values())
        }
    
    @staticmethod
    def battle_preview(left_stance: RacialFormationType = RacialFormationType.BALANCED,
                      right_stance: RacialFormationType = RacialFormationType.BALANCED):
        """Affiche un aperçu de la bataille avec les stances choisies"""
        print("⚔️ APERÇU DE BATAILLE")
        print("-" * 40)
        
        left_race_type = RaceManager.get_kingdom_race(Kingdom.LEFT)
        right_race_type = RaceManager.get_kingdom_race(Kingdom.RIGHT)
        
        if left_race_type:
            left_info = RaceManager.get_stance_info(left_race_type, left_stance)
            print(f"👈 GAUCHE: {left_info['race']} ({left_info['stance']})")
            print(f"   Formation: {left_info['formation']}")
            print(f"   Unités: {left_info['total_units']}")
            print(f"   Composition: {left_info['composition']}")
        
        if right_race_type:
            right_info = RaceManager.get_stance_info(right_race_type, right_stance)
            print(f"\n👉 DROITE: {right_info['race']} ({right_info['stance']})")
            print(f"   Formation: {right_info['formation']}")
            print(f"   Unités: {right_info['total_units']}")
            print(f"   Composition: {right_info['composition']}")
        
        print("-" * 40)
