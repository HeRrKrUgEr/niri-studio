# CLAUDE.md — Niri Studio

## Description
Éditeur de configuration graphique (GUI) pour le compositeur Wayland **Niri**.
Permet de modifier la config Niri sans éditer manuellement les fichiers KDL.

## Stack
- **Python 3.10+** + **PyQt6** (UI)
- Format de config natif : **KDL** (parseur maison minimal)
- Thème : **Catppuccin Mocha** (dark)
- Interface entièrement en **français**

## Architecture

```
niri-config-gui/
├── main.py                        # Point d'entrée
├── niri-config-gui.sh             # Script de lancement
├── niri-studio.desktop            # Intégration bureau XDG
└── niri_gui/
    ├── config/manager.py          # Lecture/écriture KDL + appels niri msg
    ├── kdl/parser.py              # Parseur KDL minimal
    └── ui/
        ├── main_window.py         # Fenêtre principale, orchestration des onglets
        ├── style.py               # Feuille de style Catppuccin Mocha
        └── tabs/
            ├── base.py            # Classe de base BaseTab
            ├── animation.py       # Onglet Animations
            ├── autostart.py       # Onglet Autostart
            ├── display.py         # Onglet Affichage (moniteurs)
            ├── input_tab.py       # Onglet Entrées (clavier, souris, touchpad)
            ├── keybinds.py        # Onglet Raccourcis (NIRI_ACTIONS + éditeur)
            ├── layout.py          # Onglet Disposition
            ├── misc.py            # Onglet Divers
            ├── rules.py           # Onglet Règles fenêtres
            └── glossary.py        # Onglet Glossaire
```

## Fichiers de config générés
Écrits dans `~/.config/niri/cfg/` (un fichier KDL par onglet) :
`animations.kdl`, `autostart.kdl`, `display.kdl`, `input.kdl`,
`keybinds.kdl`, `layout.kdl`, `misc.kdl`, `rules.kdl`

Sauvegarde `.bak` automatique avant chaque écriture.
Rechargement à chaud via `niri msg action load-config-file`.

## Points clés
- **`NIRI_ACTIONS`** dans `keybinds.py:17` : liste des actions disponibles dans l'éditeur de raccourcis (tuples `(action_id, description_fr)`).
- `BaseTab` fournit `load_data()` / `get_data()` / `to_kdl()` à surcharger.
- `config/manager.py` orchestre lecture, écriture et rechargement.
- Le parseur KDL est minimal et spécifique aux besoins de Niri Studio.

## Conventions
- Commentaires et UI en **français**.
- Noms de variables/fonctions en **anglais** (snake_case).
- Pas de framework de test en place (tests manuels).
