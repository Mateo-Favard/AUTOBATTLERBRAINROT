# AUTOBATTLER AI — Plan d'implémentation

> Référence complète : `projet.md`

---

## Phase 1 — Fondations (Units + Combat)

### 1.1 Système d'unités
- [x] `units/base.py` — Classe abstraite `Unit` (position, HP, cooldown, movement, take_damage, is_alive, update)
- [x] `units/registry.py` — Registry simple avec `@register_unit` et `create_unit()`
- [x] `units/warrior.py` — Guerrier (mêlée, tank, HP élevés)
- [x] `units/archer.py` — Archer (distance, fragile, dégâts moyens)
- [x] `units/mage.py` — Mage (distance, dégâts de zone)
- [x] `units/__init__.py` — Imports explicites des 3 unités

### 1.2 Système de combat
- [x] `combat/actions.py` — Enum des actions (ATTACK, MOVE_TOWARD, RETREAT) + dataclass Action
- [x] `combat/resolver.py` — Résout une action → crée projectile ou applique mouvement
- [x] `combat/projectile.py` — Projectiles simples + zone d'effet (AOE mage)

### 1.3 Configuration
- [x] `config.json` — Fichier unique (display, teams, units, ai)
- [x] Chargement de la config dans les classes (via dict passé au constructeur)

---

## Phase 2 — Moteur de jeu + Rendu

### 2.1 Moteur
- [x] `core/engine.py` — Boucle de jeu (spawn, update, victoire), machine à états (FIGHTING, ENDED)
- [x] `core/arena.py` — Limites du terrain vertical, spawn aléatoire des unités

### 2.2 Rendu
- [x] `core/display.py` — Rendu Pygame vertical 1080x1920 (unités, barres de vie, projectiles, score)

### 2.3 Entry point
- [x] `main.py` — Point d'entrée unique (init Pygame, charge config, lance engine)

---

## Phase 3 — Intelligence Artificielle

### 3.1 Sérialisation
- [x] `ai/state.py` — Convertit l'état du board en texte structuré pour le prompt

### 3.2 Prompts
- [x] `ai/prompts.py` — Template de prompt (état board + actions possibles + format de réponse attendu)

### 3.3 Inference
- [x] `ai/brain.py` — Interface avec le modèle 2B local (llama-cpp-python), appel async, parsing de la réponse

### 3.4 Intégration
- [x] Brancher `brain.py` dans la boucle de jeu (remplacer le choix random par l'IA)

---

## Phase 4 — Tests

- [ ] `tests/test_combat.py` — Actions, résolution, dégâts, AOE, mort d'unité
- [ ] `tests/test_ai_state.py` — Sérialisation correcte du board, actions possibles cohérentes
- [ ] `tests/test_simulation.py` — Simulation complète sans rendu (une équipe finit par gagner)

---

## Phase 5 — Polish

### 5.1 Son
- [ ] `core/sound.py` — Sons minimaux (hit, mort, victoire)

### 5.2 Nettoyage
- [ ] Supprimer tout le code legacy (ancien `core/`, `races/`, `units/common.py`, anciens mains, tests, configs)
- [ ] Supprimer assets inutilisés (`weapon/`, anciens sons)

---

## Règles transversales

- Type hints partout
- Zéro magic number — tout dans `config.json`
- Un fichier = une responsabilité
- L'IA ne bloque jamais le rendu (async)
- Chaque phase doit fonctionner indépendamment (Phase 1-2 tourne avec choix random avant Phase 3)
