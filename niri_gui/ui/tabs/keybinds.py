"""
Onglet Raccourcis clavier — éditeur complet des keybinds Niri.
"""

from PyQt6.QtWidgets import (
    QGroupBox, QVBoxLayout, QHBoxLayout, QWidget, QSplitter,
    QListWidget, QListWidgetItem, QPushButton, QFormLayout,
    QLineEdit, QComboBox, QCheckBox, QSpinBox, QLabel,
    QDialog, QDialogButtonBox, QFrame,
)
from PyQt6.QtCore import Qt

from niri_gui.ui.tabs.base import BaseTab

# ─── Actions Niri ─────────────────────────────────────────────────────────────

NIRI_ACTIONS = [
    # Lancement
    ("spawn",                              "Lancer un programme (spawn)"),
    ("spawn-sh",                           "Lancer via shell (spawn-sh)"),
    # Fenêtres
    ("close-window",                       "Fermer la fenêtre active"),
    ("fullscreen-window",                  "Plein écran"),
    ("toggle-window-floating",             "Basculer flottant"),
    ("toggle-column-tabbed-display",       "Basculer affichage en onglets"),
    ("reset-window-height",                "Réinitialiser la hauteur"),
    # Focus colonnes
    ("focus-column-left",                  "Focus colonne gauche"),
    ("focus-column-right",                 "Focus colonne droite"),
    ("focus-column-first",                 "Focus première colonne"),
    ("focus-column-last",                  "Focus dernière colonne"),
    ("focus-column-or-monitor-left",       "Focus colonne / moniteur gauche"),
    ("focus-column-or-monitor-right",      "Focus colonne / moniteur droite"),
    # Focus fenêtres
    ("focus-window-up",                    "Focus fenêtre au-dessus"),
    ("focus-window-down",                  "Focus fenêtre en-dessous"),
    ("focus-window-or-workspace-up",       "Focus fenêtre / espace haut"),
    ("focus-window-or-workspace-down",     "Focus fenêtre / espace bas"),
    # Focus espaces
    ("focus-workspace",                    "Focus espace N  [arg: numéro]"),
    ("focus-workspace-up",                 "Focus espace au-dessus"),
    ("focus-workspace-down",               "Focus espace en-dessous"),
    ("focus-workspace-previous",           "Focus espace précédent"),
    # Focus moniteurs
    ("focus-monitor-left",                 "Focus moniteur gauche"),
    ("focus-monitor-right",                "Focus moniteur droite"),
    ("focus-monitor-up",                   "Focus moniteur au-dessus"),
    ("focus-monitor-down",                 "Focus moniteur en-dessous"),
    # Déplacer colonnes
    ("move-column-left",                   "Déplacer colonne à gauche"),
    ("move-column-right",                  "Déplacer colonne à droite"),
    ("move-column-to-first",               "Déplacer colonne au début"),
    ("move-column-to-last",                "Déplacer colonne à la fin"),
    ("move-column-left-or-to-monitor-left",  "Déplacer colonne gauche / moniteur"),
    ("move-column-right-or-to-monitor-right","Déplacer colonne droite / moniteur"),
    ("move-column-to-workspace",           "Déplacer colonne vers espace N  [arg: numéro]"),
    ("move-column-to-workspace-up",        "Déplacer colonne vers espace haut"),
    ("move-column-to-workspace-down",      "Déplacer colonne vers espace bas"),
    ("move-column-to-monitor-left",        "Déplacer colonne vers moniteur gauche"),
    ("move-column-to-monitor-right",       "Déplacer colonne vers moniteur droite"),
    ("move-column-to-monitor-up",          "Déplacer colonne vers moniteur haut"),
    ("move-column-to-monitor-down",        "Déplacer colonne vers moniteur bas"),
    # Déplacer fenêtres
    ("move-window-up",                     "Déplacer fenêtre vers le haut"),
    ("move-window-down",                   "Déplacer fenêtre vers le bas"),
    ("move-window-up-or-to-workspace-up",  "Déplacer fenêtre haut / espace"),
    ("move-window-down-or-to-workspace-down","Déplacer fenêtre bas / espace"),
    ("move-window-to-workspace-up",        "Déplacer fenêtre vers espace haut"),
    ("move-window-to-workspace-down",      "Déplacer fenêtre vers espace bas"),
    ("move-window-to-monitor-left",        "Déplacer fenêtre vers moniteur gauche"),
    ("move-window-to-monitor-right",       "Déplacer fenêtre vers moniteur droite"),
    ("move-window-to-monitor-up",          "Déplacer fenêtre vers moniteur haut"),
    ("move-window-to-monitor-down",        "Déplacer fenêtre vers moniteur bas"),
    # Consommer / expulser
    ("consume-or-expel-window-left",       "Consommer/Expulser fenêtre à gauche"),
    ("consume-or-expel-window-right",      "Consommer/Expulser fenêtre à droite"),
    ("consume-window-into-column",         "Intégrer fenêtre dans la colonne"),
    ("expel-window-from-column",           "Extraire fenêtre de la colonne"),
    # Taille
    ("set-column-width",                   "Définir largeur colonne  [arg: ex. 50% ou -10%]"),
    ("set-window-height",                  "Définir hauteur fenêtre  [arg: ex. 50% ou +10%]"),
    ("switch-preset-column-width",         "Largeur colonne : preset suivant"),
    ("switch-preset-column-width-back",    "Largeur colonne : preset précédent"),
    ("expand-column-to-available-width",   "Étirer colonne à la largeur disponible"),
    ("center-column",                      "Centrer la colonne"),
    ("center-visible-columns",             "Centrer les colonnes visibles"),
    # Vue d'ensemble / UI
    ("toggle-overview",                    "Basculer la vue d'ensemble"),
    ("show-hotkey-overlay",                "Afficher l'overlay des raccourcis"),
    ("toggle-keyboard-shortcuts-inhibit",  "Basculer l'inhibiteur de raccourcis"),
    # Captures
    ("screenshot",                         "Capture d'écran (sélection)"),
    ("screenshot-screen",                  "Capture d'écran (écran entier)"),
    ("screenshot-window",                  "Capture d'écran (fenêtre active)"),
    # Système
    ("quit",                               "Quitter Niri"),
    ("power-off-monitors",                 "Éteindre les moniteurs"),
    ("suspend",                            "Mettre en veille"),
]

_MODIFIERS = ["Mod", "Ctrl", "Shift", "Alt", "Super"]
_MODIFIER_NORM = {"CTRL": "Ctrl", "SHIFT": "Shift", "ALT": "Alt", "SUPER": "Super"}

_HELP_KEY = (
    "Séquence de touches du raccourci.\n"
    "Format : [Modificateurs+]Touche\n"
    "Exemples : Mod+Return  |  Ctrl+Shift+Q  |  XF86AudioRaiseVolume\n\n"
    "Touches spéciales : Return, Escape, Tab, Space, F1–F12,\n"
    "Left, Right, Up, Down, Home, End, Delete, BackSpace,\n"
    "WheelScrollUp/Down/Left/Right, XF86Audio*, XF86Brightness*"
)


def _kdl_value(v) -> str:
    """Convertit une valeur Python en représentation KDL inline."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, str):
        safe = v.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{safe}"'
    return str(v)


def _norm_bool_prop(v) -> str:
    """Normalise une propriété booléenne KDL (true/false en minuscules)."""
    if isinstance(v, bool):
        return "true" if v else "false"
    s = str(v)
    return s.lower() if s.lower() in ("true", "false") else s


def _split_key(seq: str) -> tuple[list[str], str]:
    parts = seq.split("+")
    mods, key_parts = [], []
    found = False
    for p in parts:
        norm = _MODIFIER_NORM.get(p.upper(), p)
        if not found and norm in _MODIFIERS:
            mods.append(norm)
        else:
            found = True
            key_parts.append(p)
    return mods, "+".join(key_parts)


def _join_key(mods: list[str], key: str) -> str:
    parts = [m for m in _MODIFIERS if m in mods] + [key]
    return "+".join(p for p in parts if p)


# ─── Données d'un bind ────────────────────────────────────────────────────────

class BindData:
    __slots__ = (
        "key", "action", "action_args",
        "allow_locked", "cooldown_ms", "repeat",
        "hotkey_title", "allow_inhibiting",
    )

    def __init__(self):
        self.key = ""
        self.action = "spawn"
        self.action_args = ""
        self.allow_locked = False
        self.cooldown_ms: int = 0          # 0 = pas de cooldown
        self.repeat: str = "(défaut)"      # "(défaut)", "true", "false"
        self.hotkey_title = ""
        self.allow_inhibiting: str = "(défaut)"  # "(défaut)", "true", "false"

    def summary(self) -> str:
        flags = []
        if self.allow_locked:
            flags.append("🔓")
        if self.cooldown_ms:
            flags.append(f"⏱{self.cooldown_ms}")
        f = "  ".join(flags)
        args = f" {self.action_args}" if self.action_args else ""
        return f"{self.key:<30}  →  {self.action}{args}  {f}"

    @staticmethod
    def from_node(node) -> "BindData":
        b = BindData()
        b.key = node.name
        b.allow_locked = bool(node.prop("allow-when-locked", False))
        cdms = node.prop("cooldown-ms", None)
        b.cooldown_ms = int(cdms) if cdms is not None else 0
        rep = node.prop("repeat", None)
        b.repeat = _norm_bool_prop(rep) if rep is not None else "(défaut)"
        b.hotkey_title = str(node.prop("hotkey-overlay-title", ""))
        ai = node.prop("allow-inhibiting", None)
        b.allow_inhibiting = _norm_bool_prop(ai) if ai is not None else "(défaut)"
        if node.children:
            action_node = node.children[0]
            b.action = action_node.name
            args = action_node.args
            if action_node.name in ("spawn", "spawn-sh") and args:
                # Tous les args forment une seule commande → un string quoté
                cmd = " ".join(str(a) for a in args)
                b.action_args = f'"{cmd.replace(chr(92), chr(92)*2).replace(chr(34), chr(92)+chr(34))}"'
            else:
                b.action_args = " ".join(_kdl_value(a) for a in args)
        return b

    def to_kdl_line(self) -> str:
        props = []
        if self.hotkey_title:
            safe = self.hotkey_title.replace('"', '\\"')
            props.append(f'hotkey-overlay-title="{safe}"')
        if self.allow_locked:
            props.append("allow-when-locked=true")
        if self.cooldown_ms:
            props.append(f"cooldown-ms={self.cooldown_ms}")
        if self.repeat != "(défaut)":
            props.append(f"repeat={self.repeat}")
        if self.allow_inhibiting != "(défaut)":
            props.append(f"allow-inhibiting={self.allow_inhibiting}")
        prop_str = " ".join(props)
        if prop_str:
            prop_str = " " + prop_str

        args = f" {self.action_args}" if self.action_args else ""
        return f"    {self.key}{prop_str} {{ {self.action}{args}; }}"


# ─── Dialogue d'édition ───────────────────────────────────────────────────────

class BindDialog(QDialog):
    def __init__(self, data: BindData | None = None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Éditer un raccourci")
        self.setMinimumWidth(600)
        layout = QVBoxLayout(self)
        form = QFormLayout()

        # Séquence de touches
        self._key = QLineEdit(data.key if data else "")
        self._key.setPlaceholderText("ex: Mod+Return  ou  XF86AudioRaiseVolume")
        self._key.setToolTip(_HELP_KEY)
        form.addRow("Touches :", self._key)

        # Modificateurs rapides
        mod_w = QWidget()
        mod_l = QHBoxLayout(mod_w)
        mod_l.setContentsMargins(0, 0, 0, 0)
        self._mod_checks: dict[str, QCheckBox] = {}
        cur_mods, _ = _split_key(data.key if data else "")
        for m in _MODIFIERS:
            cb = QCheckBox(m)
            cb.setChecked(m in cur_mods)
            cb.stateChanged.connect(self._sync_mods)
            mod_l.addWidget(cb)
            self._mod_checks[m] = cb
        mod_l.addStretch()
        form.addRow("Modificateurs :", mod_w)

        # Séquence seule (sans modificateurs)
        _, cur_k = _split_key(data.key if data else "")
        self._base_key = QLineEdit(cur_k)
        self._base_key.setPlaceholderText("ex: Return, F1, Left, WheelScrollDown…")
        self._base_key.setToolTip("Touche principale (sans les modificateurs).")
        self._base_key.textChanged.connect(self._sync_from_base)
        form.addRow("Touche de base :", self._base_key)

        layout.addLayout(form)

        # Séparateur
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(sep)

        form2 = QFormLayout()

        # Action
        self._action = QComboBox()
        self._action.setEditable(True)
        for act, desc in NIRI_ACTIONS:
            self._action.addItem(f"{act}  —  {desc}", act)
        self._action.setToolTip("Action exécutée par ce raccourci.")
        if data:
            idx = next((i for i, (a, _) in enumerate(NIRI_ACTIONS) if a == data.action), -1)
            if idx >= 0:
                self._action.setCurrentIndex(idx)
            else:
                self._action.setCurrentText(data.action)
        form2.addRow("Action :", self._action)

        self._args = QLineEdit(data.action_args if data else "")
        self._args.setPlaceholderText('ex: "alacritty"  ou  1  ou  "50%"')
        self._args.setToolTip(
            "Arguments de l'action (si nécessaire).\n"
            "spawn/spawn-sh : chemin ou commande entre guillemets\n"
            "focus-workspace / move-column-to-workspace : numéro d'espace\n"
            "set-column-width : ex. 50%  ou  +10%  ou  -10%\n"
            "set-window-height : même format que set-column-width"
        )
        form2.addRow("Arguments :", self._args)

        layout.addLayout(form2)

        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.HLine)
        layout.addWidget(sep2)

        form3 = QFormLayout()
        form3.addRow(QLabel("<b>Options avancées</b>"))

        self._allow_locked = QCheckBox("Actif même quand l'écran est verrouillé")
        self._allow_locked.setToolTip(
            "allow-when-locked=true\n"
            "Utile pour les touches multimédias, volume, luminosité."
        )
        self._allow_locked.setChecked(data.allow_locked if data else False)
        form3.addRow(self._allow_locked)

        self._cooldown = QSpinBox()
        self._cooldown.setRange(0, 9999)
        self._cooldown.setSuffix(" ms  (0 = désactivé)")
        self._cooldown.setValue(data.cooldown_ms if data else 0)
        self._cooldown.setToolTip(
            "cooldown-ms : délai minimal entre deux déclenchements consécutifs.\n"
            "Utile pour limiter la vitesse des raccourcis molette."
        )
        form3.addRow("Cooldown :", self._cooldown)

        self._repeat = QComboBox()
        self._repeat.addItems(["(défaut)", "true", "false"])
        if data:
            idx = self._repeat.findText(data.repeat)
            if idx >= 0:
                self._repeat.setCurrentIndex(idx)
        self._repeat.setToolTip(
            "repeat : si la touche maintenue répète l'action.\n"
            "(défaut) = comportement Niri par défaut\n"
            "false : désactive la répétition (ex: toggle-overview)"
        )
        form3.addRow("Répétition :", self._repeat)

        self._hotkey_title = QLineEdit(data.hotkey_title if data else "")
        self._hotkey_title.setPlaceholderText("ex: Ouvrir Terminal: Alacritty")
        self._hotkey_title.setToolTip(
            "hotkey-overlay-title : description affichée dans l'overlay des raccourcis.\n"
            "Si vide, Niri génère une description automatique."
        )
        form3.addRow("Titre overlay :", self._hotkey_title)

        self._allow_inhibiting = QComboBox()
        self._allow_inhibiting.addItems(["(défaut)", "true", "false"])
        if data:
            idx = self._allow_inhibiting.findText(data.allow_inhibiting)
            if idx >= 0:
                self._allow_inhibiting.setCurrentIndex(idx)
        self._allow_inhibiting.setToolTip(
            "allow-inhibiting : si ce raccourci est bloqué quand un inhibiteur de raccourcis est actif.\n"
            "false = toujours actif même si une app bloque les raccourcis (ex: Mod+Escape)."
        )
        form3.addRow("Inhibition :", self._allow_inhibiting)

        layout.addLayout(form3)

        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def _sync_mods(self):
        _, base = _split_key(self._key.text())
        mods = [m for m, cb in self._mod_checks.items() if cb.isChecked()]
        self._key.setText(_join_key(mods, base))

    def _sync_from_base(self, base: str):
        mods = [m for m, cb in self._mod_checks.items() if cb.isChecked()]
        self._key.blockSignals(True)
        self._key.setText(_join_key(mods, base))
        self._key.blockSignals(False)

    def result_data(self) -> BindData:
        b = BindData()
        b.key = self._key.text().strip()
        # Récupère la valeur réelle de l'action (sans la description)
        idx = self._action.currentIndex()
        if 0 <= idx < len(NIRI_ACTIONS):
            b.action = NIRI_ACTIONS[idx][0]
        else:
            text = self._action.currentText().split("  —  ")[0].strip()
            b.action = text
        b.action_args = self._args.text().strip()
        b.allow_locked = self._allow_locked.isChecked()
        b.cooldown_ms = self._cooldown.value()
        b.repeat = self._repeat.currentText()
        b.hotkey_title = self._hotkey_title.text().strip()
        b.allow_inhibiting = self._allow_inhibiting.currentText()
        return b


# ─── Onglet principal ─────────────────────────────────────────────────────────

class KeybindsTab(BaseTab):

    def _build_ui(self):
        help_lbl = QLabel(
            "<b>Raccourcis clavier</b><br>"
            "Double-cliquez sur un raccourci pour le modifier.<br>"
            "Le modificateur <b>Mod</b> correspond à la touche Super/Windows par défaut dans Niri.<br>"
            "Les touches spéciales utilisent leur nom XKB : <code>Return, Escape, Tab, F1, "
            "Left, Right, Up, Down, WheelScrollDown</code>, etc."
        )
        help_lbl.setWordWrap(True)
        help_lbl.setTextFormat(Qt.TextFormat.RichText)
        self._layout.addWidget(help_lbl)

        grp = QGroupBox("Raccourcis configurés")
        vbox = QVBoxLayout(grp)

        # Filtrage
        filter_row = QHBoxLayout()
        filter_row.addWidget(QLabel("Filtrer :"))
        self._filter = QLineEdit()
        self._filter.setPlaceholderText("Rechercher par touche ou action…")
        self._filter.textChanged.connect(self._apply_filter)
        filter_row.addWidget(self._filter)
        vbox.addLayout(filter_row)

        self._list = QListWidget()
        self._list.setAlternatingRowColors(True)
        self._list.setFont(self._list.font())
        self._list.itemDoubleClicked.connect(self._edit_selected)
        vbox.addWidget(self._list)

        # Boutons
        btn_row = QHBoxLayout()
        btn_add = QPushButton("+ Ajouter")
        btn_add.clicked.connect(self._add)
        btn_row.addWidget(btn_add)

        btn_edit = QPushButton("✏ Modifier")
        btn_edit.clicked.connect(self._edit_selected)
        btn_row.addWidget(btn_edit)

        btn_dup = QPushButton("⎘ Dupliquer")
        btn_dup.clicked.connect(self._duplicate)
        btn_row.addWidget(btn_dup)

        btn_del = QPushButton("✕ Supprimer")
        btn_del.clicked.connect(self._delete_selected)
        btn_row.addWidget(btn_del)

        btn_row.addStretch()

        btn_up = QPushButton("↑")
        btn_up.clicked.connect(self._move_up)
        btn_row.addWidget(btn_up)

        btn_down = QPushButton("↓")
        btn_down.clicked.connect(self._move_down)
        btn_row.addWidget(btn_down)

        vbox.addLayout(btn_row)
        self._layout.addWidget(grp)

        self._binds: list[BindData] = []

    # ── données ───────────────────────────────────────────────────────────────

    def load(self, nodes):
        self._binds.clear()
        self._list.clear()
        binds_node = self._find(nodes, "binds")
        if binds_node and binds_node.children:
            for child in binds_node.children:
                b = BindData.from_node(child)
                self._binds.append(b)
        self._refresh_list()

    def to_kdl(self) -> str:
        lines = ["binds {", ""]
        for b in self._binds:
            lines.append(b.to_kdl_line())
        lines.append("}")
        return "\n".join(lines) + "\n"

    # ── liste ─────────────────────────────────────────────────────────────────

    def _refresh_list(self, filter_text: str = ""):
        self._list.clear()
        ft = filter_text.lower()
        for i, b in enumerate(self._binds):
            if ft and ft not in b.key.lower() and ft not in b.action.lower():
                continue
            item = QListWidgetItem(b.summary())
            item.setData(Qt.ItemDataRole.UserRole, i)
            self._list.addItem(item)

    def _apply_filter(self, text: str):
        self._refresh_list(text)

    def _current_bind_index(self) -> int:
        item = self._list.currentItem()
        if item is None:
            return -1
        return item.data(Qt.ItemDataRole.UserRole)

    # ── actions ───────────────────────────────────────────────────────────────

    def _add(self):
        dlg = BindDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            b = dlg.result_data()
            if b.key:
                self._binds.append(b)
                self._refresh_list(self._filter.text())

    def _edit_selected(self, *_):
        idx = self._current_bind_index()
        if idx < 0:
            return
        dlg = BindDialog(self._binds[idx], parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            b = dlg.result_data()
            if b.key:
                self._binds[idx] = b
                self._refresh_list(self._filter.text())

    def _duplicate(self):
        idx = self._current_bind_index()
        if idx < 0:
            return
        import copy
        dup = copy.deepcopy(self._binds[idx])
        dup.key = dup.key + "_copie"
        self._binds.insert(idx + 1, dup)
        self._refresh_list(self._filter.text())

    def _delete_selected(self):
        idx = self._current_bind_index()
        if idx >= 0:
            self._binds.pop(idx)
            self._refresh_list(self._filter.text())

    def _move_up(self):
        idx = self._current_bind_index()
        if idx > 0:
            self._binds[idx - 1], self._binds[idx] = self._binds[idx], self._binds[idx - 1]
            self._refresh_list(self._filter.text())

    def _move_down(self):
        idx = self._current_bind_index()
        if idx >= 0 and idx < len(self._binds) - 1:
            self._binds[idx], self._binds[idx + 1] = self._binds[idx + 1], self._binds[idx]
            self._refresh_list(self._filter.text())
