# AUTOBATTLER AI — Plan de Refacto MVP

## Vision

Auto-battler 2D **vertical (1080x1920)** destiné à la création de contenu **TikTok**.
Deux équipes (rouge vs bleu) s'affrontent automatiquement.
3 types d'unités : **Guerrier, Archer, Mage**.

**Innovation principale :** chaque unité prend ses décisions tactiques individuellement via un **modèle IA local (Qwen 2B)**, après chaque action terminée. Le modèle reçoit l'état du board, les actions possibles, et renvoie son choix avec une courte explication.

---

## Décisions prises

| Sujet | Décision |
|-------|----------|
| Thème | Plus de races fantasy — MVP épuré rouge vs bleu |
| Unités | 3 types : Guerrier (mêlée/tank), Archer (distance), Mage (zone) |
| IA | Modèle 2B local, décision individuelle par unité après chaque action |
| Formations | Placement aléatoire pour le MVP |
| Format | Vertical 9:16 (1080x1920) pour TikTok |
| Framework | Pygame |
| Config | Fichier JSON unique (`config.json`) |
| Architecture | Héritage (Unit → Warrior/Archer/Mage) + Registry simple avec décorateur |
| Legacy | Tout supprimer, repartir clean |
| Tests | Tests structurels : combat, sérialisation état IA, simulation |
| Projet | Solo, pas de deadline |

---

## Structure cible

```
autobattler/
├── main.py                  # Point d'entrée unique
├── config.json              # Config unique (compo, stats, display, IA)
├── core/
│   ├── engine.py            # Boucle de jeu + machine à états
│   ├── arena.py             # Limites du terrain
│   ├── display.py           # Rendu Pygame vertical 1080x1920
│   └── sound.py             # Son (simplifié)
├── units/
│   ├── base.py              # Classe abstraite Unit
│   ├── registry.py          # Registry simple + @register_unit
│   ├── warrior.py           # Guerrier — mêlée, tank
│   ├── archer.py            # Archer — distance, fragile
│   └── mage.py              # Mage — dégâts de zone, distance
├── combat/
│   ├── actions.py           # Enum/dataclass des actions possibles
│   ├── resolver.py          # Résout une action → effets sur le board
│   └── projectile.py        # Projectiles + zones d'effet
├── ai/
│   ├── brain.py             # Interface avec le modèle 2B (inference locale)
│   ├── state.py             # Sérialise l'état du board pour le prompt
│   └── prompts.py           # Templates de prompt par situation
└── tests/
    ├── test_combat.py       # Tests du resolver
    ├── test_ai_state.py     # Tests sérialisation état
    └── test_simulation.py   # Tests simulation complète
```

---

## Ce qu'on supprime de l'ancien projet

- `main.py`, `main_new.py`, `main_racial.py` (les 3 entry points legacy)
- Tout le dossier `races/` (plus de système racial)
- `core/registry/` (remplacé par `units/registry.py` simplifié)
- `core/formations/` (placement aléatoire au MVP)
- `core/builder_racial.py`, `core/race_manager.py`, `core/engine_racial.py`
- `core/countdown_manager.py`, `core/weapon_system.py`, `core/attack_animation.py`
- `units/common.py` (remplacé par les nouvelles classes)
- `config/settings.py`, `config/units/` (remplacé par `config.json` unique)
- `debug_magma.py`, `test_dynamic_colors.py`, `test_visual_display.py`
- Tous les `*_config.json` des races
- `core/enums.py` (simplifié et intégré où nécessaire)

---

## Héritage des unités

```
Unit (base.py)  — logique commune : position, HP, cooldown, movement, dégâts
 ├── Warrior    — mêlée, dégâts élevés, HP élevés
 ├── Archer     — distance, dégâts moyens, fragile
 └── Mage       — distance, dégâts de zone, fragile
```

`Unit` porte : position, HP, cooldown, movement, `take_damage()`, `is_alive()`, `update()`.
Les sous-classes définissent : `perform_attack()`, `get_available_actions()`, stats par défaut.

---

## Registry

Version simplifiée — un décorateur, un dictionnaire :

```python
# units/registry.py
UNIT_REGISTRY: dict[str, type[Unit]] = {}

def register_unit(name: str):
    def decorator(cls):
        UNIT_REGISTRY[name] = cls
        return cls
    return decorator

def create_unit(name: str, **kwargs) -> Unit:
    return UNIT_REGISTRY[name](**kwargs)
```

```python
# units/warrior.py
@register_unit("warrior")
class Warrior(Unit):
    ...
```

Pour ajouter un type d'unité : **1 fichier** avec `@register_unit` + **1 entrée** dans `config.json`.
Import explicite dans `units/__init__.py` (pas d'auto-loader magique).

---

## Boucle de jeu

```
Chaque frame (45 FPS):
  1. Pour chaque unité vivante (ordre aléatoire):
     a. SI l'unité vient de finir une action (cooldown terminé):
        - Construire l'état du board          → ai/state.py
        - Envoyer au modèle + actions dispo   → ai/brain.py
        - Recevoir : action choisie + raison  → ai/prompts.py
        - Résoudre l'action                   → combat/resolver.py
     b. SINON:
        - Continuer l'action en cours (déplacement, animation)
  2. Mettre à jour projectiles / zones d'effet
  3. Vérifier condition de victoire (une équipe à 0 unités)
  4. Rendu                                    → core/display.py
```

---

## Système IA

### Entrée (prompt envoyé au modèle)

```
État du board:
- Allié Guerrier #1 (HP: 80/120, pos: 540,800)
- Allié Archer #2 (HP: 60/60, pos: 400,900)
- Ennemi Archer #3 (HP: 30/60, pos: 600,400)
- Ennemi Mage #4 (HP: 50/50, pos: 500,300)

Ton unité: Guerrier #1 (HP: 80/120, pos: 540,800)

Actions possibles:
1. ATTACK → Archer ennemi #3 (distance: 45, HP: 30)
2. ATTACK → Mage ennemi #4 (distance: 120, HP: 50)
3. MOVE_TOWARD → Archer ennemi #3
4. MOVE_TOWARD → Mage ennemi #4
5. RETREAT → s'éloigner de l'ennemi le plus proche

Choisis une action (numéro):
```

### Sortie attendue

```
1
REASON: cible faible à portée
```

### Inference

- **Locale** via `llama-cpp-python` ou `transformers`
- **Appel async** pour ne pas bloquer le rendu
- Config dans `config.json` : chemin du modèle, max_tokens, temperature

---

## Actions par type d'unité

| Action | Guerrier | Archer | Mage |
|--------|----------|--------|------|
| ATTACK (cible unique) | Mêlée, dégâts élevés | Distance, dégâts moyens | — |
| ATTACK (zone) | — | — | Distance, dégâts zone (AOE) |
| MOVE_TOWARD (cible) | Oui | Oui | Oui |
| RETREAT | Oui | Oui | Oui |

Extensible ensuite : HEAL, BUFF, DASH, SHIELD...

---

## Configuration (`config.json`)

```json
{
  "display": {
    "width": 1080,
    "height": 1920,
    "fps": 45
  },
  "teams": {
    "red": {
      "color": [220, 60, 60],
      "composition": { "warrior": 3, "archer": 2, "mage": 1 }
    },
    "blue": {
      "color": [60, 100, 220],
      "composition": { "warrior": 3, "archer": 2, "mage": 1 }
    }
  },
  "units": {
    "warrior": {
      "hp": 120,
      "damage": 25,
      "range": 40,
      "speed": 3,
      "cooldown": 30,
      "radius": 14
    },
    "archer": {
      "hp": 60,
      "damage": 18,
      "range": 200,
      "speed": 4,
      "cooldown": 45,
      "radius": 10
    },
    "mage": {
      "hp": 50,
      "damage": 30,
      "range": 150,
      "speed": 2,
      "cooldown": 60,
      "radius": 10,
      "aoe_radius": 50
    }
  },
  "ai": {
    "model_path": "models/qwen-2b.gguf",
    "max_tokens": 20,
    "temperature": 0.7
  }
}
```

---

## Ordre d'implémentation

| Étape | Quoi | Détail |
|-------|------|--------|
| 1 | `units/base.py` + `registry.py` | Classe Unit abstraite + registry simple |
| 2 | `warrior.py`, `archer.py`, `mage.py` | Les 3 types avec héritage |
| 3 | `combat/actions.py` + `resolver.py` | Système d'actions (random d'abord, IA après) |
| 4 | `config.json` + chargement | Config unique avec stats, compo, display |
| 5 | `core/engine.py` + `arena.py` | Boucle de jeu minimale |
| 6 | `core/display.py` | Rendu Pygame vertical |
| 7 | `combat/projectile.py` | Projectiles + AOE |
| 8 | `tests/` | Tests combat, état IA, simulation |
| 9 | `ai/brain.py` + `state.py` + `prompts.py` | Intégration modèle 2B |
| 10 | `core/sound.py` | Son minimal |

---

## Principes de code

- **Héritage propre** : `Unit` → sous-classes, chaque sous-classe ne définit que ce qui la différencie
- **Registry simple** : un décorateur `@register_unit`, pas d'auto-loader complexe
- **Un fichier = une responsabilité**
- **Config externe** : zéro magic number dans le code, tout dans `config.json`
- **Type hints** partout
- **Extensible** : ajouter un type d'unité = 1 fichier + 1 entrée config + 1 import
- **Composition quand l'héritage ne suffit pas** (ex: système IA découplé des unités)
- **Async pour l'IA** : l'inference ne bloque jamais le rendu
