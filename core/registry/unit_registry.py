"""
Registry Pattern pour l'enregistrement automatique des unités
Permet d'ajouter de nouvelles classes sans modifier le builder
"""
from typing import Dict, Type, Optional
from core.enums import UnitType
from core.utils import Vector2
from core.enums import Kingdom


class UnitRegistry:
    """Registre central pour toutes les classes d'unités"""
    
    _registry: Dict[UnitType, Type] = {}
    
    @classmethod
    def register(cls, unit_type: UnitType, unit_class: Type):
        """Enregistrer une classe d'unité"""
        cls._registry[unit_type] = unit_class
        print(f"✅ Unité enregistrée: {unit_type.value} -> {unit_class.__name__}")
    
    @classmethod
    def create_unit(cls, unit_type: UnitType, pos: Vector2, kingdom: Kingdom):
        """Factory method pour créer une unité via le registre"""
        if unit_type not in cls._registry:
            raise ValueError(f"Type d'unité non enregistré: {unit_type}")
        
        unit_class = cls._registry[unit_type]
        return unit_class(pos, kingdom, unit_type)
    
    @classmethod
    def get_registered_types(cls) -> list:
        """Retourne la liste des types enregistrés"""
        return list(cls._registry.keys())
    
    @classmethod
    def is_registered(cls, unit_type: UnitType) -> bool:
        """Vérifie si un type d'unité est enregistré"""
        return unit_type in cls._registry
    
    @classmethod
    def clear_registry(cls):
        """Vider le registre (pour les tests)"""
        cls._registry.clear()


def register_unit(unit_type: UnitType):
    """Décorateur pour l'auto-enregistrement des unités"""
    def decorator(unit_class):
        UnitRegistry.register(unit_type, unit_class)
        return unit_class
    return decorator
