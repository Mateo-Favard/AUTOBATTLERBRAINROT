# 🎮 AUTOBATTLER BRAINROT - Documentation Complète

## 📋 Table des matières
1. [Vue d'ensemble](#vue-densemble)
2. [Architecture du projet](#architecture-du-projet)
3. [Installation et lancement](#installation-et-lancement)
4. [Système de jeu](#système-de-jeu)
5. [Architecture modulaire](#architecture-modulaire)
6. [Guide du développeur](#guide-du-développeur)
7. [Ajouter du contenu](#ajouter-du-contenu)
8. [État actuel et TODO](#état-actuel-et-todo)

---

## 🎯 Vue d'ensemble

**AUTOBATTLER BRAINROT** est un jeu de combat automatique développé en Python avec Pygame. Le but est de créer du contenu automatisé pour des plateformes de streaming/vidéo. Les unités combattent automatiquement dans une arène avec différentes races, formations et stratégies.

### Caractéristiques principales
- 🏰 **3 races jouables** : Orcs, Elfes, Nains
- ⚔️ **Système de combat automatique** avec IA pour chaque unité
- 🎭 **Formations tactiques** spécifiques à chaque race
- 🔧 **Architecture modulaire** permettant l'ajout facile de contenu
- 🎨 **Système d'armes visuelles** pour chaque unité
- 📊 **Configuration JSON** pour un équilibrage facile

---

## 🏗️ Architecture du projet

```
AUTOBATTLERBRAINROT/
│
├── 📂 core/                    # Cœur du système
│   ├── engine_racial.py        # Moteur principal du jeu
│   ├── unit_base.py           # Classe de base pour toutes les unités
│   ├── race_manager.py        # Gestionnaire des races
│   ├── config_manager.py      # Gestionnaire de configuration JSON
│   ├── builder_racial.py      # Constructeur d'armées
│   ├── arena.py              # Gestion de l'arène de combat
│   ├── projectile.py         # Système de projectiles
│   ├── countdown_manager.py   # Décompte avant combat
│   ├── display.py            # Affichage et UI
│   ├── 📂 registry/          # Système d'enregistrement automatique
│   │   ├── unit_registry.py  # Registre des unités
│   │   ├── race_registry.py  # Registre des races
│   │   └── auto_loader.py    # Chargeur automatique
│   └── 📂 formations/        # Système de formations
│       └── formation_strategies.py
│
├── 📂 races/                  # Races modulaires
│   ├── race_base.py          # Classe abstraite pour les races
│   ├── 📂 orcs/              # Race Orc
│   │   ├── orc_race.py       # Configuration de la race
│   │   ├── orc_config.json   # Stats et paramètres
│   │   ├── 📂 units/         # Unités spécifiques
│   │   └── 📂 formations/    # Formations spécifiques
│   ├── 📂 elves/             # Race Elfe
│   └── 📂 dwarfs/            # Race Nain
│
├── 📂 units/                  # Unités communes
│   └── common.py             # Warrior, Archer, Assassin génériques
│
├── 📂 config/                 # Configuration
│   ├── settings.py           # Paramètres du jeu
│   ├── game_config.json     # Configuration générale
│   └── 📂 units/            # Configurations d'unités (nouveau système)
│
├── 📂 weapon/                 # Images d'armes
│   └── [UNIT_TYPE]/weapon.png
│
├── 📂 assets/                 # Ressources
│   ├── 📂 sounds/            # Sons
│   └── 📂 speech/            # Voix
│
└── main_racial.py            # Point d'entrée principal
```

---

## 🚀 Installation et lancement

### Prérequis
```bash
# Python 3.8+
pip install pygame
```

### Lancement
```bash
python main_racial.py
```

### Contrôles en jeu
| Touche | Action |
|--------|--------|
| **R** | Redémarrer la bataille |
| **SPACE** | Passer le décompte |
| **Q/E** | Changer la stance Gauche/Droite |
| **Z/C** | Changer la race Gauche/Droite |
| **1** | Toutes les armées en mode Agressif |
| **2** | Toutes les armées en mode Défensif |
| **3** | Toutes les armées en mode Équilibré |
| **S** | Afficher l'état du système |
| **P** | Aperçu de la prochaine bataille |
| **ESC** | Quitter |

---

## ⚙️ Système de jeu

### 🎭 Les Races

#### **Orcs** - Force brute
- **Couleur** : Vert (120, 200, 120)
- **Spécialité** : Dégâts élevés, résistance
- **Unités spéciales** :
  - ORC_WARRIOR : Tank de base renforcé
  - ORC_BERSERKER : DPS frénétique
  - ORC_WARLORD : Tank lourd avec bouclier

#### **Elfes** - Agilité et magie
- **Couleur** : Bleu (120, 160, 255)
- **Spécialité** : Vitesse, soin, précision
- **Unités spéciales** :
  - ELF_RANGER : Tireur d'élite agile
  - ELF_HEALER : Soigneur avec aura de régénération

#### **Nains** - Défense et technologie
- **Couleur** : Brun (160, 120, 80)
- **Spécialité** : Défense, armes lourdes
- **Unités spéciales** :
  - DWARF_GUARDIAN : Tank avec contre-attaque
  - DWARF_CROSSBOWMAN : Tireur perçant
  - DWARF_BALLISTA : Artillerie lourde

### 🗺️ Formations tactiques

Chaque race a 3 formations selon la stance :
- **Aggressive** : Formations d'attaque frontale
- **Defensive** : Formations défensives
- **Balanced** : Formations équilibrées

---

## 🔧 Architecture modulaire

### Système de Registry

Le projet utilise un **pattern Registry** pour l'enregistrement automatique :

```python
# Décorateur pour auto-enregistrement
@register_unit(UnitType.ORC_WARRIOR)
class OrcWarrior(Unit):
    # ...

# Utilisation
unit = UnitRegistry.create_unit(UnitType.ORC_WARRIOR, position, kingdom)
```

### Configuration JSON

Chaque race a son fichier de configuration :

```json
{
  "race_info": {
    "name": "Clan des Orcs",
    "color": [120, 200, 120],
    "description": "..."
  },
  "base_units": {
    "ORC_WARRIOR": {
      "max_hp": 140,
      "damage": 35,
      // ...
    }
  },
  "unit_modifiers": {
    // Modificateurs raciaux
  },
  "army_compositions": {
    "aggressive": {
      "ORC_WARRIOR": 2,
      "ORC_BERSERKER": 2
    }
  }
}
```

### Flux d'exécution

1. **Initialisation** (`main_racial.py`)
   - Charge les configurations JSON
   - Enregistre toutes les unités/races/formations
   - Démarre le moteur de jeu

2. **Création de bataille** (`builder_racial.py`)
   - Sélectionne les races pour chaque royaume
   - Choisit les formations selon les stances
   - Applique les modificateurs raciaux
   - Positionne les unités

3. **Combat** (`engine_racial.py`)
   - Décompte cinématique
   - Update des unités (IA individuelle)
   - Gestion des projectiles et collisions
   - Détection de fin de combat

4. **IA des unités** (`unit_base.py`)
   - `get_target()` : Sélection de cible
   - `update_behavior()` : Déplacement tactique
   - `perform_attack()` : Exécution d'attaque

---

## 👨‍💻 Guide du développeur

### Ajouter une nouvelle race

1. **Créer le dossier de la race**
```
races/new_race/
├── new_race.py
├── new_race_config.json
├── units/
│   └── new_unit.py
└── formations/
    └── new_formations.py
```

2. **Créer la classe de race**
```python
# races/new_race/new_race.py
from races.race_base import RaceBase
from core.registry.race_registry import register_race

@register_race(RaceType.NEW_RACE)
class NewRace(RaceBase):
    def get_race_name(self) -> str:
        return "Nouvelle Race"
    # ...
```

3. **Ajouter la configuration JSON**
```json
{
  "race_info": {
    "name": "Nouvelle Race",
    "color": [R, G, B]
  },
  "base_units": { /* ... */ },
  "army_compositions": { /* ... */ }
}
```

4. **Enregistrer dans l'enum**
```python
# core/enums.py
class RaceType(Enum):
    ORC = "ORC"
    ELF = "ELF" 
    DWARF = "DWARF"
    NEW_RACE = "NEW_RACE"  # Ajouter ici
```

### Ajouter une nouvelle unité

1. **Créer la classe d'unité**
```python
# races/orcs/units/new_unit.py
from core.unit_base import Unit
from core.registry.unit_registry import register_unit

@register_unit(UnitType.NEW_UNIT)
class NewUnit(Unit):
    def get_target(self, all_units):
        # Logique de ciblage
        
    def perform_attack(self, target, projectiles):
        # Logique d'attaque
```

2. **Ajouter l'image d'arme**
```
weapon/NEWUNIT/weapon.png
```

3. **Configurer les stats**
```json
// Dans race_config.json
"base_units": {
  "NEW_UNIT": {
    "max_hp": 100,
    "damage": 20,
    // ...
  }
}
```

### Système d'armes

Les armes sont chargées automatiquement depuis `weapon/[UNIT_TYPE]/weapon.png`.
Le système normalise le nom de l'unité en majuscules et sans underscores.

### Modificateurs raciaux

Les modificateurs sont appliqués multiplicativement :
```json
"unit_modifiers": {
  "WARRIOR": {
    "max_hp": 1.2,      // +20% HP
    "damage": 0.8,      // -20% dégâts
    "dash_speed": 1.5   // +50% vitesse
  }
}
```

---

## 📝 État actuel et TODO

### ✅ Fonctionnalités implémentées
- [x] Système de races modulaire
- [x] Formations tactiques par race
- [x] Configuration JSON pour l'équilibrage
- [x] Système d'armes visuelles
- [x] Registry pattern pour l'extensibilité
- [x] IA individuelle pour chaque unité
- [x] Décompte cinématique
- [x] Affichage des noms de races

### 🔄 En cours
- [ ] Optimisation des performances
- [ ] Équilibrage des races

### 📋 TODO List
- [ ] **Contenu**
  - [ ] Ajouter plus de races (Humains, Démons, etc.)
  - [ ] Plus d'unités spéciales par race
  - [ ] Nouvelles formations tactiques
  - [ ] Capacités spéciales uniques

- [ ] **Système**
  - [ ] Système de particules pour les effets
  - [ ] Animations d'attaque améliorées
  - [ ] Sons spécifiques par race/unité
  - [ ] Système de stats de fin de combat

- [ ] **Automatisation**
  - [ ] Mode tournoi automatique
  - [ ] Export de statistiques
  - [ ] Génération de thumbnails
  - [ ] Intégration OBS pour streaming

- [ ] **UI/UX**
  - [ ] Menu principal
  - [ ] Écran de sélection des races
  - [ ] Visualisation des stats en temps réel
  - [ ] Replay system

### 🐛 Bugs connus
- Les projectiles peuvent parfois traverser plusieurs unités
- L'IA peut parfois bloquer dans les coins
- Équilibrage : Les Elfes sont actuellement trop puissants contre les Orcs

---

## 📞 Contact et contribution

Projet développé pour générer du contenu automatisé. 
Pour toute question ou contribution, voir les issues GitHub.

### Structure de commit recommandée
```
feat: Nouvelle fonctionnalité
fix: Correction de bug
balance: Ajustement d'équilibrage
refactor: Refactorisation du code
docs: Documentation
style: Formatage, pas de changement de code
```

---

## 🎮 Tips pour reprendre le projet

1. **Commencer par `main_racial.py`** pour comprendre le flux
2. **Lire `core/engine_racial.py`** pour la boucle de jeu
3. **Explorer `races/orcs/`** comme exemple de race complète
4. **Modifier `orc_config.json`** pour tester l'équilibrage
5. **Utiliser les touches S et P** en jeu pour debug

Le système est conçu pour être **extensible** : ajouter du contenu ne nécessite pas de modifier le code existant, juste d'ajouter de nouveaux modules qui s'enregistrent automatiquement.

---

*Dernière mise à jour : Décembre 2024*
*Version : 1.0.0 - Système Racial Modulaire*
