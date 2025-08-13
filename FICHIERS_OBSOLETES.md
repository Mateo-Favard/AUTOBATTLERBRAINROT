# 🧹 FICHIERS OBSOLÈTES - Auto Battler Racial

## 📁 **Fichiers déplacés/obsolètes**

### **✅ Ancien système de configuration centralisé**
- `config/stats_OLD.json` - **OBSOLÈTE** - Ancien fichier centralisé
- Remplacé par : `races/*/config.json` + `config/game_config.json`

### **✅ Anciennes formations**
- `formations_OLD/` - **OBSOLÈTE** - Anciennes formations hardcodées
- Remplacées par : `races/*/formations/` + `core/formations/`

### **✅ Scripts de développement**
- `test_*.py` - Scripts de test pendant développement
- `demo_*.py` - Démos intermédiaires

## 🎯 **Structure finale recommandée**

```
📁 AUTOBATTLERBRAINROT/
├── 🎮 main_racial.py              # PRINCIPAL - Système racial complet
├── 📚 README_RACIAL.md            # Documentation principale
├── 📚 README_CONFIG_MODULAIRE.md  # Guide config modulaire
├── 🗂️ GUIDE_FICHIERS.md          # Ce guide
├── 
├── 🏗️ races/                      # Écosystèmes raciaux
│   ├── orcs/
│   │   ├── orc_config.json        # Config Orcs
│   │   ├── orc_race.py
│   │   ├── formations/
│   │   └── units/
│   └── elves/
│       ├── elf_config.json        # Config Elfes
│       ├── elf_race.py
│       ├── formations/
│       └── units/
├── 
├── ⚙️ config/
│   ├── game_config.json           # Config générale jeu
│   └── stats_OLD.json             # OBSOLÈTE - conservé pour référence
├── 
└── 🏗️ core/                       # Moteur modulaire
    ├── config_manager.py          # NOUVEAU - Gestionnaire configs
    ├── race_manager.py
    ├── registry/
    └── formations/
```

## 🚀 **Commandes essentielles**

```bash
# Lancer le jeu racial complet
python main_racial.py

# Tester le système de configuration modulaire
python test_config_final.py

# Lancer version modulaire (sans races)
python main_new.py

# Version originale (legacy)
python main.py
```

## 🔧 **Pour nettoyer complètement (optionnel)**

Si vous voulez supprimer tous les fichiers de développement :

```bash
# Supprimer anciens builders/moteurs
rm core/builder.py core/builder_new.py
rm core/engine.py core/engine_new.py

# Supprimer scripts de test
rm test_*.py demo_*.py

# Supprimer anciennes formations
rm -rf formations_OLD/

# Garder seulement l'essentiel
```

**⚠️ Recommandation :** Gardez les fichiers `main.py` et `main_new.py` pour comparaison !

## 📊 **Architecture finale obtenue**

### **🎯 Avant : Système monolithique**
- 1 fichier stats.json (1500+ lignes)
- Formations hardcodées
- Aucune extensibilité

### **🎯 Après : Système modulaire racial**
- Configuration par race (80 lignes chacune)
- Auto-enregistrement complet
- Extensibilité infinie
- Maintenance isolée

---

# 🎉 **MIGRATION TERMINÉE !**

✅ **Configuration modulaire par race**  
✅ **Système legacy préservé**  
✅ **Documentation complète**  
✅ **Tests fonctionnels**  

**🚀 Votre auto-battler est maintenant un système AAA modulaire !**
