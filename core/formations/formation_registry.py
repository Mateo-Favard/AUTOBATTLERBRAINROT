"""
Registry Pattern pour les formations
Système modulaire d'enregistrement des formations
"""
from typing import Dict, Type, Callable, List, Tuple
from abc import ABC, abstractmethod
from core.enums import FormationType, Kingdom, UnitType
from core.utils import Vector2


class FormationStrategy(ABC):
    """Interface abstraite pour toutes les formations"""
    
    @abstractmethod
    def calculate_positions(self, composition: Dict[str, int], kingdom: Kingdom, 
                          arena_bounds: Tuple[float, float, float, float]) -> List[Tuple[Vector2, UnitType]]:
        """Calcule les positions pour une composition donnée"""
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """Retourne le nom de la formation"""
        pass
    
    @abstractmethod
    def get_description(self) -> str:
        """Retourne la description de la formation"""
        pass


class FormationRegistry:
    """Registre central pour toutes les formations"""
    
    _formations: Dict[FormationType, FormationStrategy] = {}
    _default_formation: FormationType = FormationType.LINES
    
    @classmethod
    def register(cls, formation_type: FormationType, formation_strategy: FormationStrategy):
        """Enregistrer une stratégie de formation"""
        cls._formations[formation_type] = formation_strategy
        print(f"✅ Formation enregistrée: {formation_type.value} -> {formation_strategy.get_name()}")
    
    @classmethod
    def get_formation(cls, formation_type: FormationType) -> FormationStrategy:
        """Récupérer une formation par son type"""
        if formation_type not in cls._formations:
            print(f"⚠️ Formation {formation_type.value} non trouvée, utilisation de {cls._default_formation.value}")
            return cls._formations[cls._default_formation]
        return cls._formations[formation_type]
    
    @classmethod
    def get_available_formations(cls) -> List[FormationType]:
        """Retourne la liste des formations disponibles"""
        return list(cls._formations.keys())
    
    @classmethod
    def set_default_formation(cls, formation_type: FormationType):
        """Définir la formation par défaut"""
        if formation_type in cls._formations:
            cls._default_formation = formation_type
            print(f"🎯 Formation par défaut: {formation_type.value}")
        else:
            print(f"❌ Impossible de définir {formation_type.value} comme défaut: non enregistrée")
    
    @classmethod
    def get_default_formation(cls) -> FormationType:
        """Retourne la formation par défaut"""
        return cls._default_formation
    
    @classmethod
    def clear_registry(cls):
        """Vider le registre (pour les tests)"""
        cls._formations.clear()


def register_formation(formation_type: FormationType):
    """Décorateur pour l'auto-enregistrement des formations"""
    def decorator(formation_class):
        formation_instance = formation_class()
        FormationRegistry.register(formation_type, formation_instance)
        return formation_class
    return decorator
