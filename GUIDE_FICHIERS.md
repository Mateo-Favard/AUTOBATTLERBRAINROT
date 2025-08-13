# 🗂️ GUIDE DES FICHIERS - Auto Battler Racial

## 🚀 **FICHIERS PRINCIPAUX (À UTILISER)**

### **Points d'entrée**
- `main_racial.py` - **🎮 PRINCIPAL** - Système racial complet
- `main_new.py` - Système modulaire (sans races)
- `main.py` - Système original (legacy)

### **Architecture raciale**
- `races/` - **🏗️ CŒUR** - Écosystèmes raciaux complets
- `core/race_manager.py` - Gestionnaire centralisé
- `core/builder_racial.py` - Builder utilisant races
- `core/engine_racial.py` - Moteur avec contrôles raciaux

### **Système modulaire**
- `core/registry/` - Auto-enregistrement (unités, races, formations)
- `core/formations/` - Formations génériques
- `config/stats.json` - Configuration centrale

### **Documentation**
- `README_RACIAL.md` - **📚 GUIDE COMPLET** du système racial
- `README_MODULAIRE.md` - Guide système modulaire
- `README.md` - Documentation originale

## 🗑️ **FICHIERS OBSOLÈTES (PEUVENT ÊTRE SUPPRIMÉS)**

### **Anciens builders et moteurs**
- `core/builder.py` - ❌ Builder original hardcodé
- `core/builder_new.py` - ❌ Builder intermédiaire
- `core/engine.py` - ❌ Moteur original
- `core/engine_new.py` - ❌ Moteur intermédiaire

### **Formations anciennes**
- `formations_OLD/` - ❌ Anciennes formations (déplacées)

### **Scripts de test**
- `test_racial.py` - ❌ Tests de développement
- `test_racial_fixed.py` - ❌ Tests de développement
- `demo_modulaire.py` - ❌ Démo intermédiaire

### **Exemples de développement**
- `examples/` - ❌ Exemples pour comprendre (gardez si utile)

## 🎯 **COMMANDES ESSENTIELLES**

```bash
# Lancer le jeu complet
python main_racial.py

# Lancer version modulaire (sans races)
python main_new.py

# Lancer version originale
python main.py
```

## 🏗️ **HIÉRARCHIE RECOMMANDÉE**

```
📁 AUTOBATTLERBRAINROT/
├── 🎮 main_racial.py          # Point d'entrée principal
├── 📚 README_RACIAL.md        # Documentation principale
├── 🏗️ races/                  # Écosystèmes raciaux
├── ⚙️ core/                   # Moteur modulaire
├── 📊 config/                 # Configuration
└── 🗂️ GUIDE_FICHIERS.md      # Ce fichier
```

## 🧹 **POUR NETTOYER (OPTIONNEL)**

Si vous voulez supprimer les fichiers obsolètes :

```bash
# Supprimer anciens builders
rm core/builder.py core/builder_new.py

# Supprimer anciens moteurs  
rm core/engine.py core/engine_new.py

# Supprimer scripts de test
rm test_*.py demo_*.py

# Garder seulement l'essentiel
```

**⚠️ Attention :** Gardez `main.py` et `main_new.py` pour comparaison !
