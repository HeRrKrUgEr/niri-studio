"""
Onglet Glossaire — référence des actions, mots-clés et syntaxe des binds Niri.
"""

from PyQt6.QtWidgets import (
    QScrollArea, QWidget, QVBoxLayout, QHBoxLayout,
    QGroupBox, QLabel, QLineEdit, QFrame,
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont


# ─── Données ──────────────────────────────────────────────────────────────────
#
# (action, arguments, description, exemple)

_SECTIONS: list[tuple[str, list[tuple[str, str, str, str]]]] = [

    # ── Lancement d'applications ──────────────────────────────────────────────
    ("Lancement d'applications", [
        ("spawn",
         '"cmd" "arg1" …',
         "Lance un programme externe.",
         'Mod+Return { spawn "alacritty"; }'),
        ("spawn-sh",
         '"commande shell"',
         "Lance une commande via /bin/sh (permet pipes, &&, etc.).",
         'Mod+D { spawn-sh "rofi -show drun"; }'),
    ]),

    # ── Fenêtres ──────────────────────────────────────────────────────────────
    ("Fenêtres", [
        ("close-window",
         "—",
         "Ferme la fenêtre active.",
         'Mod+Q { close-window; }'),
        ("fullscreen-window",
         "—",
         "Bascule le plein écran de la fenêtre active.",
         'Mod+F { fullscreen-window; }'),
        ("toggle-window-floating",
         "—",
         "Bascule la fenêtre entre mode tuilé et flottant.",
         'Mod+V { toggle-window-floating; }'),
        ("toggle-column-tabbed-display",
         "—",
         "Bascule l'affichage en onglets pour la colonne active.",
         'Mod+W { toggle-column-tabbed-display; }'),
        ("reset-window-height",
         "—",
         "Réinitialise la hauteur de la fenêtre à sa valeur par défaut.",
         'Mod+Shift+R { reset-window-height; }'),
        ("maximize-column",
         "—",
         "Maximise la colonne active à la largeur de l'écran.",
         'Mod+M { maximize-column; }'),
        ("expand-column-to-available-width",
         "—",
         "Étire la colonne active pour occuper toute la largeur disponible (hors autres colonnes).",
         'Mod+Shift+M { expand-column-to-available-width; }'),
        ("center-column",
         "—",
         "Centre horizontalement la colonne active dans la vue.",
         'Mod+C { center-column; }'),
        ("center-visible-columns",
         "—",
         "Centre toutes les colonnes visibles dans la vue.",
         'Mod+Shift+C { center-visible-columns; }'),
    ]),

    # ── Focus – Colonnes ──────────────────────────────────────────────────────
    ("Focus – Colonnes", [
        ("focus-column-left",
         "—",
         "Donne le focus à la colonne de gauche.",
         'Mod+Left { focus-column-left; }'),
        ("focus-column-right",
         "—",
         "Donne le focus à la colonne de droite.",
         'Mod+Right { focus-column-right; }'),
        ("focus-column-first",
         "—",
         "Donne le focus à la première colonne de l'espace de travail.",
         'Mod+Home { focus-column-first; }'),
        ("focus-column-last",
         "—",
         "Donne le focus à la dernière colonne de l'espace de travail.",
         'Mod+End { focus-column-last; }'),
        ("focus-column-or-monitor-left",
         "—",
         "Focus colonne gauche ; si déjà au bord, focus moniteur gauche.",
         'Mod+Left { focus-column-or-monitor-left; }'),
        ("focus-column-or-monitor-right",
         "—",
         "Focus colonne droite ; si déjà au bord, focus moniteur droite.",
         'Mod+Right { focus-column-or-monitor-right; }'),
    ]),

    # ── Focus – Fenêtres ──────────────────────────────────────────────────────
    ("Focus – Fenêtres dans une colonne", [
        ("focus-window-up",
         "—",
         "Donne le focus à la fenêtre au-dessus dans la même colonne.",
         'Mod+Up { focus-window-up; }'),
        ("focus-window-down",
         "—",
         "Donne le focus à la fenêtre en-dessous dans la même colonne.",
         'Mod+Down { focus-window-down; }'),
        ("focus-window-or-workspace-up",
         "—",
         "Focus fenêtre au-dessus ; si en haut de colonne, focus espace de travail précédent.",
         'Mod+Up { focus-window-or-workspace-up; }'),
        ("focus-window-or-workspace-down",
         "—",
         "Focus fenêtre en-dessous ; si en bas de colonne, focus espace de travail suivant.",
         'Mod+Down { focus-window-or-workspace-down; }'),
    ]),

    # ── Focus – Espaces de travail ────────────────────────────────────────────
    ("Focus – Espaces de travail", [
        ("focus-workspace",
         "N  (entier ≥ 1)",
         "Focus l'espace de travail numéro N.",
         'Mod+1 { focus-workspace 1; }'),
        ("focus-workspace-up",
         "—",
         "Focus l'espace de travail au-dessus du courant.",
         'Mod+WheelScrollUp cooldown-ms=150 { focus-workspace-up; }'),
        ("focus-workspace-down",
         "—",
         "Focus l'espace de travail en-dessous du courant.",
         'Mod+WheelScrollDown cooldown-ms=150 { focus-workspace-down; }'),
        ("focus-workspace-previous",
         "—",
         "Retourne à l'espace de travail précédemment actif (alt-tab d'espaces).",
         'Mod+Tab { focus-workspace-previous; }'),
        ("focus-named-workspace",
         '"nom"',
         "Focus l'espace de travail portant ce nom.",
         'Mod+G { focus-named-workspace "gaming"; }'),
    ]),

    # ── Focus – Moniteurs ─────────────────────────────────────────────────────
    ("Focus – Moniteurs", [
        ("focus-monitor-left",
         "—",
         "Donne le focus au moniteur à gauche.",
         'Mod+Shift+Left { focus-monitor-left; }'),
        ("focus-monitor-right",
         "—",
         "Donne le focus au moniteur à droite.",
         'Mod+Shift+Right { focus-monitor-right; }'),
        ("focus-monitor-up",
         "—",
         "Donne le focus au moniteur au-dessus.",
         'Mod+Shift+Up { focus-monitor-up; }'),
        ("focus-monitor-down",
         "—",
         "Donne le focus au moniteur en-dessous.",
         'Mod+Shift+Down { focus-monitor-down; }'),
    ]),

    # ── Déplacer – Colonnes ───────────────────────────────────────────────────
    ("Déplacer – Colonnes", [
        ("move-column-left",
         "—",
         "Déplace la colonne active vers la gauche.",
         'Mod+Ctrl+Left { move-column-left; }'),
        ("move-column-right",
         "—",
         "Déplace la colonne active vers la droite.",
         'Mod+Ctrl+Right { move-column-right; }'),
        ("move-column-to-first",
         "—",
         "Déplace la colonne active en premier.",
         'Mod+Ctrl+Home { move-column-to-first; }'),
        ("move-column-to-last",
         "—",
         "Déplace la colonne active en dernier.",
         'Mod+Ctrl+End { move-column-to-last; }'),
        ("move-column-left-or-to-monitor-left",
         "—",
         "Déplace la colonne à gauche ; au bord → moniteur gauche.",
         'Mod+Ctrl+Left { move-column-left-or-to-monitor-left; }'),
        ("move-column-right-or-to-monitor-right",
         "—",
         "Déplace la colonne à droite ; au bord → moniteur droite.",
         'Mod+Ctrl+Right { move-column-right-or-to-monitor-right; }'),
        ("move-column-to-workspace",
         "N  (entier ≥ 1)",
         "Déplace la colonne vers l'espace de travail N.",
         'Mod+Ctrl+1 { move-column-to-workspace 1; }'),
        ("move-column-to-workspace-up",
         "—",
         "Déplace la colonne vers l'espace de travail au-dessus.",
         'Mod+Ctrl+WheelScrollUp { move-column-to-workspace-up; }'),
        ("move-column-to-workspace-down",
         "—",
         "Déplace la colonne vers l'espace de travail en-dessous.",
         'Mod+Ctrl+WheelScrollDown { move-column-to-workspace-down; }'),
        ("move-column-to-monitor-left",
         "—",
         "Déplace la colonne vers le moniteur gauche.",
         'Mod+Shift+Ctrl+Left { move-column-to-monitor-left; }'),
        ("move-column-to-monitor-right",
         "—",
         "Déplace la colonne vers le moniteur droite.",
         'Mod+Shift+Ctrl+Right { move-column-to-monitor-right; }'),
        ("move-column-to-monitor-up",
         "—",
         "Déplace la colonne vers le moniteur au-dessus.",
         'Mod+Shift+Ctrl+Up { move-column-to-monitor-up; }'),
        ("move-column-to-monitor-down",
         "—",
         "Déplace la colonne vers le moniteur en-dessous.",
         'Mod+Shift+Ctrl+Down { move-column-to-monitor-down; }'),
    ]),

    # ── Déplacer – Fenêtres dans colonne ─────────────────────────────────────
    ("Déplacer – Fenêtres dans une colonne", [
        ("move-window-up",
         "—",
         "Déplace la fenêtre active vers le haut dans sa colonne.",
         'Mod+Ctrl+Up { move-window-up; }'),
        ("move-window-down",
         "—",
         "Déplace la fenêtre active vers le bas dans sa colonne.",
         'Mod+Ctrl+Down { move-window-down; }'),
        ("move-window-up-or-to-workspace-up",
         "—",
         "Déplace la fenêtre en haut ; si déjà en tête → espace de travail au-dessus.",
         'Mod+Ctrl+Up { move-window-up-or-to-workspace-up; }'),
        ("move-window-down-or-to-workspace-down",
         "—",
         "Déplace la fenêtre en bas ; si déjà en queue → espace de travail en-dessous.",
         'Mod+Ctrl+Down { move-window-down-or-to-workspace-down; }'),
        ("move-window-to-workspace",
         "N  (entier ≥ 1)",
         "Déplace la fenêtre vers l'espace de travail N.",
         'Mod+Shift+1 { move-window-to-workspace 1; }'),
        ("move-window-to-workspace-up",
         "—",
         "Déplace la fenêtre vers l'espace de travail au-dessus.",
         'Mod+Shift+Up { move-window-to-workspace-up; }'),
        ("move-window-to-workspace-down",
         "—",
         "Déplace la fenêtre vers l'espace de travail en-dessous.",
         'Mod+Shift+Down { move-window-to-workspace-down; }'),
        ("move-window-to-monitor-left",
         "—",
         "Déplace la fenêtre vers le moniteur gauche.",
         'Mod+Shift+Left { move-window-to-monitor-left; }'),
        ("move-window-to-monitor-right",
         "—",
         "Déplace la fenêtre vers le moniteur droite.",
         'Mod+Shift+Right { move-window-to-monitor-right; }'),
        ("move-window-to-monitor-up",
         "—",
         "Déplace la fenêtre vers le moniteur au-dessus.",
         'Mod+Shift+Up { move-window-to-monitor-up; }'),
        ("move-window-to-monitor-down",
         "—",
         "Déplace la fenêtre vers le moniteur en-dessous.",
         'Mod+Shift+Down { move-window-to-monitor-down; }'),
    ]),

    # ── Colonnes – Consommer / Expulser ───────────────────────────────────────
    ("Colonnes – Empiler et séparer", [
        ("consume-window-into-column",
         "—",
         "Intègre la fenêtre suivante (à droite) dans la colonne active, en empilant.",
         'Mod+BracketRight { consume-window-into-column; }'),
        ("expel-window-from-column",
         "—",
         "Extrait la fenêtre active de sa colonne pour en faire une colonne seule.",
         'Mod+BracketLeft { expel-window-from-column; }'),
        ("consume-or-expel-window-left",
         "—",
         "Si la colonne a plusieurs fenêtres → expulse à gauche ; sinon → consomme depuis la gauche.",
         'Mod+Comma { consume-or-expel-window-left; }'),
        ("consume-or-expel-window-right",
         "—",
         "Si la colonne a plusieurs fenêtres → expulse à droite ; sinon → consomme depuis la droite.",
         'Mod+Period { consume-or-expel-window-right; }'),
    ]),

    # ── Taille ────────────────────────────────────────────────────────────────
    ("Taille des colonnes et fenêtres", [
        ("set-column-width",
         '"valeur"',
         "Définit la largeur de la colonne. Valeurs : \"50%\" (proportion), \"800\" (pixels), \"+10%\" / \"-100\" (relatif).",
         'Mod+Minus { set-column-width "-10%"; }\nMod+Equal { set-column-width "+10%"; }'),
        ("set-window-height",
         '"valeur"',
         "Définit la hauteur de la fenêtre. Mêmes formats que set-column-width.",
         'Mod+Shift+Minus { set-window-height "-10%"; }'),
        ("switch-preset-column-width",
         "—",
         "Cycle à travers les largeurs prédéfinies (preset-column-widths dans layout).",
         'Mod+R { switch-preset-column-width; }'),
        ("switch-preset-window-height",
         "—",
         "Cycle à travers les hauteurs prédéfinies (preset-window-heights dans layout).",
         'Mod+Shift+R { switch-preset-window-height; }'),
    ]),

    # ── Vue d'ensemble / Interface ────────────────────────────────────────────
    ("Vue d'ensemble et interface", [
        ("toggle-overview",
         "—",
         "Bascule la vue d'ensemble (overview) montrant tous les espaces de travail.",
         'Mod+grave { toggle-overview; }'),
        ("show-hotkey-overlay",
         "—",
         "Affiche la superposition des raccourcis clavier configurés.",
         'Mod+F1 { show-hotkey-overlay; }'),
        ("toggle-keyboard-shortcuts-inhibit",
         "—",
         "Active/désactive l'inhibition des raccourcis (utile pour applications qui capturent le clavier).",
         'Mod+Escape { toggle-keyboard-shortcuts-inhibit; }'),
    ]),

    # ── Captures d'écran ──────────────────────────────────────────────────────
    ("Captures d'écran", [
        ("screenshot",
         "—",
         "Ouvre l'interface de sélection de zone pour une capture d'écran.",
         'Print { screenshot; }'),
        ("screenshot-screen",
         "—",
         "Capture l'écran entier immédiatement.",
         'Ctrl+Print { screenshot-screen; }'),
        ("screenshot-window",
         "—",
         "Capture la fenêtre active.",
         'Alt+Print { screenshot-window; }'),
    ]),

    # ── Système ───────────────────────────────────────────────────────────────
    ("Système", [
        ("quit",
         "—",
         "Quitte Niri. Ajouter skip-confirmation pour ne pas demander de confirmation.",
         'Ctrl+Alt+Delete { quit; }\nCtrl+Alt+Delete { quit skip-confirmation=true; }'),
        ("power-off-monitors",
         "—",
         "Éteint tous les moniteurs (veille d'écran).",
         'Mod+Shift+P { power-off-monitors; }'),
        ("suspend",
         "—",
         "Met le système en veille (suspend-then-hibernate selon la config système).",
         'Mod+Shift+S { suspend; }'),
    ]),

    # ── Propriétés de bind ────────────────────────────────────────────────────
    ("Propriétés des raccourcis (modificateurs de bind)", [
        ("cooldown-ms",
         "entier (ms)",
         "Délai minimal en millisecondes entre deux déclenchements consécutifs du même bind. Indispensable pour les actions sur molette.",
         'Mod+WheelScrollUp cooldown-ms=150 { focus-workspace-up; }'),
        ("allow-when-locked",
         "true / false",
         "Si true, le raccourci reste actif même quand l'écran est verrouillé. Utile pour les touches multimédias et de luminosité.",
         'XF86AudioRaiseVolume allow-when-locked=true { spawn "wpctl" "set-volume" "@DEFAULT_AUDIO_SINK@" "0.1+"; }'),
        ("repeat",
         "true / false",
         "Contrôle si l'action est répétée quand la touche est maintenue. Par défaut Niri répète certaines actions et pas d'autres.",
         'Mod+WheelScrollDown repeat=false cooldown-ms=150 { focus-workspace-down; }'),
        ("allow-inhibiting",
         "true / false",
         "Si false, ce raccourci est actif même quand un inhibiteur de raccourcis est en cours (ex: jeu en plein écran). Défaut = true.",
         'Mod+Escape allow-inhibiting=false { toggle-keyboard-shortcuts-inhibit; }'),
        ("hotkey-overlay-title",
         '"texte"',
         "Description personnalisée affichée dans l'overlay des raccourcis (show-hotkey-overlay). Si absent, Niri génère un titre automatique.",
         'Mod+Return hotkey-overlay-title="Ouvrir Terminal" { spawn "alacritty"; }'),
    ]),

    # ── Touches spéciales ─────────────────────────────────────────────────────
    ("Touches spéciales et noms XKB", [
        ("WheelScrollUp / WheelScrollDown",
         "—",
         "Molette souris vers le haut / bas. Toujours utiliser avec cooldown-ms.",
         'Mod+WheelScrollUp cooldown-ms=150 { focus-workspace-up; }'),
        ("WheelScrollLeft / WheelScrollRight",
         "—",
         "Molette souris latérale (scroll horizontal).",
         'Mod+WheelScrollLeft cooldown-ms=150 { focus-column-left; }'),
        ("TouchpadScrollUp / TouchpadScrollDown",
         "—",
         "Défilement pavé tactile vertical. Identique aux molettes pour les binds.",
         'Mod+TouchpadScrollUp { set-column-width "+5%"; }'),
        ("XF86AudioRaiseVolume / XF86AudioLowerVolume",
         "—",
         "Touches multimédias volume +/-.",
         'XF86AudioRaiseVolume allow-when-locked=true { spawn "wpctl" "set-volume" "@DEFAULT_AUDIO_SINK@" "0.1+"; }'),
        ("XF86AudioMute",
         "—",
         "Touche muet.",
         'XF86AudioMute allow-when-locked=true { spawn "wpctl" "set-mute" "@DEFAULT_AUDIO_SINK@" "toggle"; }'),
        ("XF86AudioMicMute",
         "—",
         "Touche muet microphone.",
         'XF86AudioMicMute { spawn "wpctl" "set-mute" "@DEFAULT_AUDIO_SOURCE@" "toggle"; }'),
        ("XF86MonBrightnessUp / XF86MonBrightnessDown",
         "—",
         "Touches luminosité écran +/-.",
         'XF86MonBrightnessUp allow-when-locked=true { spawn "brightnessctl" "set" "5%+"; }'),
        ("Return, Escape, Tab, Space",
         "—",
         "Touches nommées courantes. Utiliser leur nom anglais XKB exact.",
         'Mod+Return { spawn "foot"; }'),
        ("BackSpace, Delete, Insert",
         "—",
         "Touches d'édition.",
         'Mod+Shift+BackSpace { close-window; }'),
        ("F1 … F12",
         "—",
         "Touches de fonction.",
         'Mod+F11 { fullscreen-window; }'),
        ("Left, Right, Up, Down",
         "—",
         "Flèches directionnelles.",
         'Mod+Left { focus-column-left; }'),
        ("Home, End, Page_Up, Page_Down",
         "—",
         "Touches de navigation.",
         'Mod+Home { focus-column-first; }'),
        ("Print",
         "—",
         "Touche Impr. écran.",
         'Print { screenshot; }'),
        ("grave",
         "—",
         "Touche accent grave / tilde (` ~).",
         'Mod+grave { toggle-overview; }'),
        ("minus, equal, bracketleft, bracketright, …",
         "—",
         "Touches de ponctuation référencées par leur nom XKB en minuscules.",
         'Mod+minus { set-column-width "-10%"; }'),
    ]),

    # ── Modificateurs ─────────────────────────────────────────────────────────
    ("Modificateurs", [
        ("Mod",
         "—",
         "Alias de Niri pour la touche Logo/Super/Windows. Configuré dans niri lui-même, pas XKB.",
         'Mod+Return { spawn "alacritty"; }'),
        ("Super",
         "—",
         "Touche Logo/Windows (identique à Mod si non remappé).",
         'Super+L { spawn "swaylock"; }'),
        ("Ctrl",
         "—",
         "Touche Contrôle.",
         'Ctrl+Alt+T { spawn "alacritty"; }'),
        ("Shift",
         "—",
         "Touche Majuscule.",
         'Mod+Shift+Q { close-window; }'),
        ("Alt",
         "—",
         "Touche Alt.",
         'Alt+F4 { close-window; }'),
    ]),
]


# ─── Widget d'une entrée ──────────────────────────────────────────────────────

class _EntryWidget(QFrame):
    """Une entrée : action | arguments | description + exemple."""

    _MONO = None

    @classmethod
    def _get_mono(cls) -> QFont:
        if cls._MONO is None:
            cls._MONO = QFont("Monospace")
            cls._MONO.setPointSize(9)
        return cls._MONO

    def __init__(self, action: str, args: str, desc: str, example: str, parent=None):
        super().__init__(parent)
        self.setFrameShape(QFrame.Shape.StyledPanel)

        root = QVBoxLayout(self)
        root.setContentsMargins(8, 6, 8, 6)
        root.setSpacing(4)

        # Ligne supérieure : action + args + description
        top = QHBoxLayout()
        top.setSpacing(10)

        act_lbl = QLabel(action)
        act_lbl.setFont(self._get_mono())
        act_lbl.setMinimumWidth(290)
        act_lbl.setMaximumWidth(290)
        act_lbl.setWordWrap(True)
        act_lbl.setStyleSheet("color: #7dcfff; font-weight: bold;")
        act_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        top.addWidget(act_lbl)

        if args and args != "—":
            args_lbl = QLabel(args)
            args_lbl.setFont(self._get_mono())
            args_lbl.setStyleSheet("color: #e0af68;")
            args_lbl.setMinimumWidth(140)
            args_lbl.setMaximumWidth(140)
            args_lbl.setWordWrap(True)
            args_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            top.addWidget(args_lbl)
        else:
            spacer = QLabel()
            spacer.setMinimumWidth(140)
            spacer.setMaximumWidth(140)
            top.addWidget(spacer)

        desc_lbl = QLabel(desc)
        desc_lbl.setWordWrap(True)
        desc_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        top.addWidget(desc_lbl, 1)

        root.addLayout(top)

        # Exemple(s)
        if example:
            for line in example.strip().splitlines():
                ex_lbl = QLabel(line)
                ex_lbl.setFont(self._get_mono())
                ex_lbl.setStyleSheet(
                    "color: #9ece6a; background: rgba(0,0,0,0.15); "
                    "padding: 1px 4px; border-radius: 3px;"
                )
                ex_lbl.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
                root.addWidget(ex_lbl)

        self._action = action.lower()
        self._desc   = desc.lower()
        self._args   = args.lower()

    def matches(self, q: str) -> bool:
        return not q or q in self._action or q in self._desc or q in self._args


# ─── Onglet ───────────────────────────────────────────────────────────────────

class GlossaryTab(QScrollArea):
    """Onglet lecture seule — référence des actions et mots-clés Niri."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        self._central = QWidget()
        self._outer   = QVBoxLayout(self._central)
        self._outer.setContentsMargins(16, 16, 16, 16)
        self._outer.setSpacing(10)
        self.setWidget(self._central)

        self._sections: list[tuple[QGroupBox, list[_EntryWidget]]] = []
        self._timer = QTimer(singleShot=True)
        self._timer.timeout.connect(self._apply_filter)

        self._build_ui()
        self._outer.addStretch()

    def _build_ui(self):
        title = QLabel("Référence des actions et mots-clés Niri")
        f = title.font()
        f.setPointSize(14)
        f.setBold(True)
        title.setFont(f)
        self._outer.addWidget(title)

        sub = QLabel(
            "Toutes les actions utilisables dans les blocs <code>binds { }</code> et autres contextes, "
            "avec leurs arguments, modificateurs de bind et noms de touches spéciales."
        )
        sub.setWordWrap(True)
        sub.setTextFormat(Qt.TextFormat.RichText)
        sub.setStyleSheet("color: #888;")
        self._outer.addWidget(sub)

        # Légende
        leg = QFrame()
        leg.setFrameShape(QFrame.Shape.StyledPanel)
        leg_row = QHBoxLayout(leg)
        leg_row.setContentsMargins(8, 3, 8, 3)
        mono = QFont("Monospace")
        mono.setPointSize(8)

        def _h(t, w=None):
            l = QLabel(f"<b>{t}</b>")
            l.setFont(mono)
            if w:
                l.setMinimumWidth(w)
                l.setMaximumWidth(w)
            return l

        leg_row.addWidget(_h("Action / Mot-clé", 290))
        leg_row.addWidget(_h("Arguments", 140))
        leg_row.addWidget(_h("Description + Exemple"))
        self._outer.addWidget(leg)

        # Recherche
        s_row = QHBoxLayout()
        s_row.addWidget(QLabel("Recherche :"))
        self._search = QLineEdit()
        self._search.setPlaceholderText("Filtrer par action, argument ou description…")
        self._search.textChanged.connect(lambda _: self._timer.start(150))
        self._search.setClearButtonEnabled(True)
        s_row.addWidget(self._search)
        self._outer.addLayout(s_row)

        # Sections
        for sec_name, entries in _SECTIONS:
            grp = QGroupBox(sec_name)
            vbox = QVBoxLayout(grp)
            vbox.setSpacing(3)
            vbox.setContentsMargins(4, 8, 4, 8)

            widgets: list[_EntryWidget] = []
            for action, args, desc, example in entries:
                w = _EntryWidget(action, args, desc, example)
                vbox.addWidget(w)
                widgets.append(w)

            self._sections.append((grp, widgets))
            self._outer.addWidget(grp)

    def _apply_filter(self):
        q = self._search.text().strip().lower()
        for grp, widgets in self._sections:
            vis = 0
            for w in widgets:
                show = w.matches(q)
                w.setVisible(show)
                vis += show
            grp.setVisible(vis > 0)
