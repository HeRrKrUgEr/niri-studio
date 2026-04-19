# Niri Studio

**Éditeur de configuration visuel pour le compositeur Wayland [Niri](https://github.com/YaLTeR/niri).**

Niri Studio permet de configurer Niri entièrement via une interface graphique, sans éditer manuellement les fichiers KDL. Les modifications sont sauvegardées directement dans vos fichiers de configuration et peuvent être appliquées à chaud sans redémarrer.

![Licence](https://img.shields.io/badge/licence-MIT-blue)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![PyQt6](https://img.shields.io/badge/PyQt6-6.x-green)
![Niri](https://img.shields.io/badge/Niri-compatible-purple)

---

## Fonctionnalités

| Onglet | Description |
|--------|-------------|
| ⚡ **Animations** | Configuration des animations (spring / easing) pour chaque transition |
| 🚀 **Autostart** | Commandes lancées au démarrage (`spawn`, `spawn-sh`) |
| 🖥 **Affichage** | Configuration des moniteurs (résolution, échelle, position, VRR, transform) |
| ⌨ **Entrées** | Clavier (XKB), pavé tactile, souris, comportement du focus |
| 🔑 **Raccourcis** | Éditeur complet de raccourcis clavier avec 60+ actions Niri |
| ▦ **Disposition** | Espacement, largeurs de colonnes, anneaux de focus, bordures, struts |
| ⚙ **Divers** | prefer-no-csd, chemin des captures d'écran, thème de curseur, variables d'environnement |
| 📋 **Règles** | Règles de fenêtres et de calques avec modèles prédéfinis |
| 📖 **Glossaire** | Référence consultable de toutes les actions, touches spéciales et propriétés de bind Niri |

**Autres points forts :**

- Lecture et écriture au format **KDL** (format natif de Niri)
- **Rechargement à chaud** de la configuration via `niri msg action load-config-file`
- **Sauvegarde automatique** (fichiers `.bak`) à chaque écriture
- Détection automatique des moniteurs connectés via `niri msg outputs`
- Thème sombre **Catppuccin Mocha**
- Interface entièrement en **français**

---

## Prérequis

- **Python 3.10** ou supérieur
- **PyQt6**
- **Niri** installé et en cours d'exécution (session Wayland active)

---

## Installation

### 1. Cloner le dépôt

```bash
git clone https://github.com/HeRrKrUgEr/niri-config-gui.git
cd niri-config-gui
```

### 2. Installer les dépendances Python

Avec pip (environnement virtuel recommandé) :

```bash
python -m venv .venv
source .venv/bin/activate
pip install PyQt6
```

Ou directement via votre gestionnaire de paquets système :

```bash
# Arch Linux / CachyOS
sudo pacman -S python-pyqt6

# Debian / Ubuntu
sudo apt install python3-pyqt6

# Fedora
sudo dnf install python3-qt6
```

### 3. Préparer le répertoire de configuration Niri

Niri Studio lit et écrit dans `~/.config/niri/cfg/`. Ce répertoire doit exister :

```bash
mkdir -p ~/.config/niri/cfg
```

Votre fichier `~/.config/niri/config.kdl` principal doit inclure les fichiers du dossier `cfg/`. Exemple :

```kdl
// ~/.config/niri/config.kdl
include "cfg/animations.kdl"
include "cfg/autostart.kdl"
include "cfg/display.kdl"
include "cfg/input.kdl"
include "cfg/keybinds.kdl"
include "cfg/layout.kdl"
include "cfg/misc.kdl"
include "cfg/rules.kdl"
```

> Si ces fichiers n'existent pas encore, Niri Studio les créera automatiquement lors de la première sauvegarde.

### 4. Lancer l'application

```bash
python main.py
```

Ou via le script shell fourni :

```bash
bash niri-config-gui.sh
```

### 5. (Optionnel) Intégration bureau

Pour faire apparaître Niri Studio dans le lanceur d'applications de votre environnement de bureau :

```bash
cp niri-studio.desktop ~/.local/share/applications/
```

Éditez le chemin `Exec=` dans ce fichier pour pointer vers votre installation.

---

## Structure du projet

```
niri-config-gui/
├── main.py                     # Point d'entrée
├── niri-config-gui.sh          # Script de lancement shell
├── niri-studio.desktop         # Intégration bureau (XDG)
├── assets/                     # Icônes
└── niri_gui/
    ├── config/
    │   └── manager.py          # Lecture/écriture des fichiers + appels Niri
    ├── kdl/
    │   └── parser.py           # Parseur KDL minimal
    └── ui/
        ├── main_window.py      # Fenêtre principale et orchestration
        ├── style.py            # Feuille de style (thème Catppuccin Mocha)
        └── tabs/
            ├── base.py         # Classe de base pour tous les onglets
            ├── animation.py
            ├── autostart.py
            ├── display.py
            ├── input_tab.py
            ├── keybinds.py
            ├── layout.py
            ├── misc.py
            ├── rules.py
            └── glossary.py
```

---

## Utilisation

1. **Lancer** Niri Studio depuis votre session Niri (Wayland requis pour la détection des moniteurs et le rechargement à chaud).
2. **Naviguer** entre les onglets pour modifier chaque section de votre configuration.
3. **Sauvegarder** :
   - *Sauvegarder l'onglet* : écrit uniquement l'onglet actif dans son fichier KDL.
   - *Tout sauvegarder* : écrit tous les onglets.
   - *Appliquer & Recharger Niri* : sauvegarde tout et recharge la configuration à chaud.

Les fichiers sont écrits dans `~/.config/niri/cfg/`. Une copie de sauvegarde `.bak` est créée automatiquement avant chaque écriture.

---

## Format des fichiers de configuration

Niri Studio génère des fichiers au format **KDL**. Exemple pour les animations :

```kdl
animations {
    workspace-switch {
        spring damping-ratio=1.0 stiffness=800 epsilon=0.0001
    }
    window-open {
        duration-ms 200
        curve "ease-out-cubic"
    }
}
```

Exemple pour les raccourcis :

```kdl
binds {
    Mod+Return { spawn "alacritty"; }
    Mod+Q { close-window; }
    Mod+Shift+Q { quit; }
}
```

---

## Licence

Ce projet est distribué sous licence **MIT**. Voir le fichier `LICENSE` pour les détails.

---

## Contribuer

Les contributions sont les bienvenues. Pour signaler un bug ou proposer une amélioration, ouvrez une issue ou une pull request sur le dépôt GitHub.
