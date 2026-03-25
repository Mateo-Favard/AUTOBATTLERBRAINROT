# CLAUDE.md — Autobattler AI

## Projet

Auto-battler 2D vertical (1080x1920) en Python/Pygame pour TikTok. Deux équipes (rouge/bleu), 3 types d'unités (Guerrier, Archer, Mage), décisions tactiques par modèle IA 2B local. Voir `projet.md` pour la spec complète et `plan.md` pour le plan d'implémentation.

## Workflow

### Avant de coder

1. Lire `plan.md` pour savoir où on en est (cases cochées = fait)
2. Identifier la prochaine tâche non cochée
3. Lire uniquement les fichiers nécessaires à cette tâche — ne pas explorer tout le projet
4. Si la tâche dépend d'un autre fichier, lire seulement l'interface (classe, signatures, types) pas l'implémentation complète

### Pendant le code

- **Un fichier à la fois.** Écrire, valider, passer au suivant.
- **Ne pas relire ce qu'on vient d'écrire** sauf si un bug apparaît.
- **Ne pas refactorer** du code qui n'est pas dans la tâche en cours.
- **Pas de commentaires évidents.** Commenter uniquement la logique non triviale.
- **Pas de docstrings sauf sur les classes et méthodes publiques.**
- **Type hints obligatoires** sur les signatures de fonctions.

### Après le code

1. Cocher la tâche dans `plan.md`
2. Si la tâche est la dernière d'une phase, le signaler

### Économie de contexte

- Ne pas lister/explorer les fichiers qu'on connaît déjà
- Ne pas résumer ce qu'on vient de faire sauf si demandé
- Ne pas relire `projet.md` ou `plan.md` en entier à chaque tâche — lire uniquement la section pertinente
- Utiliser des agents parallèles pour les tâches indépendantes
- Écrire directement avec Write pour les nouveaux fichiers, Edit pour les modifications

## Conventions de code

### Python

- Python 3.10+
- Type hints sur toutes les signatures
- `from __future__ import annotations` en haut de chaque fichier
- snake_case pour fonctions/variables, PascalCase pour classes
- Imports groupés : stdlib → third-party → local (séparés par une ligne vide)
- Pas de wildcard imports (`from x import *`)
- f-strings pour le formatage

### Architecture

- Héritage : `Unit` → `Warrior`, `Archer`, `Mage`
- Registry avec décorateur `@register_unit`
- Config chargée depuis `config.json` unique
- Un fichier = une responsabilité
- Zéro magic number dans le code — tout dans config.json

### Structure

```
autobattler/
├── main.py
├── config.json
├── core/       (engine, arena, display, sound)
├── units/      (base, registry, warrior, archer, mage)
├── combat/     (actions, resolver, projectile)
├── ai/         (brain, state, prompts)
└── tests/
```

## Commandes

```bash
# Lancer le jeu
python main.py

# Lancer les tests
python -m pytest tests/ -v

# Lancer un test spécifique
python -m pytest tests/test_combat.py -v
```

## Ce qu'il ne faut PAS faire

- Toucher au code legacy (dossiers `races/`, `core/` ancien, anciens mains) — il sera supprimé en phase 5
- Créer des fichiers en dehors de la structure cible
- Ajouter des dépendances sans en parler d'abord
- Over-engineer : pas d'abstraction pour un seul usage
- Écrire du code "au cas où" — uniquement ce que la tâche demande
