"""
Onglet Règles — window-rule et layer-rule de Niri.
"""

import copy
from PyQt6.QtWidgets import (
    QGroupBox, QVBoxLayout, QHBoxLayout, QSplitter, QWidget,
    QListWidget, QListWidgetItem, QPushButton, QFormLayout,
    QCheckBox, QSpinBox, QDoubleSpinBox, QComboBox, QLabel,
    QLineEdit, QScrollArea, QFrame, QDialog, QDialogButtonBox,
    QTabWidget, QTextEdit,
)
from PyQt6.QtCore import Qt

from niri_gui.ui.tabs.base import BaseTab


# ─── Règles prédéfinies ────────────────────────────────────────────────────────

_PRESETS = [
    {
        "label": "Arrondir toutes les fenêtres",
        "match": [],
        "exclude": [],
        "options": {
            "geometry-corner-radius": 12,
            "clip-to-geometry": True,
        },
    },
    {
        "label": "Fenêtres Steam flottantes (popups)",
        "match": [("app-id", "steam")],
        "exclude": [("title", "^[Ss]team$")],
        "options": {
            "open-floating": True,
        },
    },
    {
        "label": "Toasts Steam (coin bas-droite)",
        "match": [("app-id", "steam"), ("title", r"^notificationtoasts_\d+_desktop$")],
        "exclude": [],
        "options": {
            "default-floating-position": ("__props__", [], {"x": 10, "y": 10, "relative-to": "bottom-right"}),
            "open-focused": False,
        },
    },
    {
        "label": "Dialogue / fenêtre modale flottante",
        "match": [("is-window-cast-target", "false")],
        "exclude": [],
        "options": {
            "open-floating": True,
        },
    },
    {
        "label": "Fenêtre picture-in-picture",
        "match": [("title", "Picture-in-Picture")],
        "exclude": [],
        "options": {
            "open-floating": True,
            "default-floating-position": ("__props__", [], {"x": 20, "y": 20, "relative-to": "bottom-right"}),
        },
    },
    {
        "label": "Masquer de la capture d'écran (streamers)",
        "match": [("app-id", "obs")],
        "exclude": [],
        "options": {
            "block-out-from": "screen-capture",
        },
    },
    {
        "label": "Fenêtre toujours maximisée",
        "match": [("app-id", "")],
        "exclude": [],
        "options": {
            "open-maximized": True,
        },
    },
]


# ─── Données d'une règle ──────────────────────────────────────────────────────

class RuleData:
    def __init__(self):
        self.kind = "window-rule"   # "window-rule" ou "layer-rule"
        self.match: list[tuple[str, str]] = []    # [(key, pattern)]
        self.exclude: list[tuple[str, str]] = []
        self.options: dict = {}

    def summary(self) -> str:
        parts = []
        for k, v in self.match[:2]:
            parts.append(f"{k}={v[:20]}")
        s = self.kind.replace("-rule", "")
        if parts:
            s += "  match:" + " ".join(parts)
        opts = list(self.options.keys())[:3]
        if opts:
            s += "  →  " + ", ".join(opts)
        return s

    @staticmethod
    def from_node(node) -> "RuleData":
        r = RuleData()
        r.kind = node.name
        if node.children:
            for c in node.children:
                if c.name in ("match", "exclude"):
                    items = []
                    for k, v in c.props.items():
                        items.append((k, str(v)))
                    for a in c.args:
                        items.append(("", str(a)))
                    if c.name == "match":
                        r.match.extend(items)
                    else:
                        r.exclude.extend(items)
                else:
                    # Option : on stocke soit la valeur arg, soit les props inline
                    if c.props:
                        # Nœud avec propriétés (ex: default-floating-position x=10 y=10)
                        r.options[c.name] = ("__props__", c.args, c.props)
                    elif c.name == "default-floating-position":
                        # Requiert obligatoirement des props x=/y= — ignorer si absent
                        pass
                    elif c.args:
                        r.options[c.name] = c.first_arg()
                    else:
                        # Nœud flag (aucun arg, aucune prop) → équivalent à true
                        r.options[c.name] = True
        return r

    def to_kdl(self) -> str:
        lines = [f"{self.kind} {{"]
        for k, v in self.match:
            if k:
                lines.append(f'    match {k}="{_esc(str(v))}"')
            else:
                lines.append(f'    match "{_esc(str(v))}"')
        for k, v in self.exclude:
            if k:
                lines.append(f'    exclude {k}=r#"{v}"#')
            else:
                lines.append(f'    exclude r#"{v}"#')
        for opt, val in self.options.items():
            if val == "__flag__":
                # Drapeau sans valeur (ex: always-center-single-column)
                lines.append(f"    {opt}")
            elif isinstance(val, tuple) and val[0] == "__props__":
                # Nœud avec propriétés inline (ex: default-floating-position x=10 y=10)
                _, args, props = val
                parts = [str(a) for a in args]
                for pk, pv in props.items():
                    if isinstance(pv, str):
                        parts.append(f'{pk}="{_esc(pv)}"')
                    else:
                        parts.append(f"{pk}={pv}")
                lines.append(f"    {opt} {' '.join(parts)}")
            elif val is True:
                lines.append(f"    {opt} true")
            elif val is False:
                lines.append(f"    {opt} false")
            elif isinstance(val, str):
                lines.append(f'    {opt} "{_esc(val)}"')
            else:
                lines.append(f"    {opt} {val}")
        lines.append("}")
        return "\n".join(lines)


def _esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')


# ─── Dialogue de condition ─────────────────────────────────────────────────────

class _CondDialog(QDialog):
    _KEYS_WINDOW = [
        "app-id", "title", "is-focused",
        "is-active-in-column", "is-floating", "is-fullscreen",
        "is-window-cast-target", "at-startup",
    ]
    _KEYS_LAYER = ["namespace"]

    def __init__(self, kind: str = "window-rule", key: str = "", val: str = "",
                 parent=None):
        super().__init__(parent)
        self.setWindowTitle("Condition de correspondance")
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self._key = QComboBox()
        self._key.setEditable(True)
        keys = self._KEYS_WINDOW if kind == "window-rule" else self._KEYS_LAYER
        self._key.addItems(keys)
        if key:
            self._key.setCurrentText(key)
        self._key.setToolTip(
            "Propriété à tester.\n"
            "app-id : identifiant de l'application (wayland app-id)\n"
            "title : titre de la fenêtre\n"
            "is-floating : la fenêtre est-elle flottante ?\n"
            "is-fullscreen : plein écran ?\n"
            "namespace (layer) : namespace de la layer-surface"
        )
        form.addRow("Propriété :", self._key)

        self._val = QLineEdit(val)
        self._val.setPlaceholderText("valeur ou expression régulière")
        self._val.setToolTip(
            "Valeur ou regex à faire correspondre.\n"
            "Exemples :\n"
            "  steam            → correspondance exacte\n"
            "  ^org\\.gnome\\.  → regex : commence par org.gnome.\n"
            "  .*Terminal.*     → contient 'Terminal'"
        )
        form.addRow("Valeur / Regex :", self._val)
        layout.addLayout(form)

        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def result_data(self) -> tuple[str, str]:
        return self._key.currentText().strip(), self._val.text().strip()


# ─── Panneau d'édition d'une règle ────────────────────────────────────────────

class RuleEditor(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._rule: RuleData | None = None

        # Onglets édition
        tabs = QTabWidget()

        # ── Conditions match ──────────────────────────────────────────────────
        match_w = QWidget()
        mv = QVBoxLayout(match_w)

        mv.addWidget(QLabel("<b>match</b> — la règle s'applique quand toutes les conditions sont vraies"))

        self._match_list = QListWidget()
        self._match_list.setMaximumHeight(100)
        mv.addWidget(self._match_list)
        m_btns = QHBoxLayout()
        for lbl, fn in [("+ Ajouter", self._add_match), ("✕ Supprimer", self._del_match)]:
            b = QPushButton(lbl)
            b.clicked.connect(fn)
            m_btns.addWidget(b)
        m_btns.addStretch()
        mv.addLayout(m_btns)

        mv.addWidget(QLabel("<b>exclude</b> — exclut les fenêtres correspondant à ces conditions"))

        self._excl_list = QListWidget()
        self._excl_list.setMaximumHeight(100)
        mv.addWidget(self._excl_list)
        e_btns = QHBoxLayout()
        for lbl, fn in [("+ Ajouter", self._add_excl), ("✕ Supprimer", self._del_excl)]:
            b = QPushButton(lbl)
            b.clicked.connect(fn)
            e_btns.addWidget(b)
        e_btns.addStretch()
        mv.addLayout(e_btns)
        tabs.addTab(match_w, "Conditions")

        # ── Options ───────────────────────────────────────────────────────────
        opts_w = QScrollArea()
        opts_w.setWidgetResizable(True)
        opts_inner = QWidget()
        opts_form = QFormLayout(opts_inner)

        def _sb(lo, hi, val, tip=""):
            s = QSpinBox()
            s.setRange(lo, hi)
            s.setValue(val)
            if tip:
                s.setToolTip(tip)
            return s

        def _cb(tip=""):
            c = QCheckBox()
            if tip:
                c.setToolTip(tip)
            return c

        self._opt_radius = _sb(0, 100, 0,
            "geometry-corner-radius : arrondi des coins en pixels.\n"
            "Nécessite clip-to-geometry pour que les coins soient bien découpés.")
        opts_form.addRow(QLabel("Arrondi des coins (px)"), self._opt_radius)

        self._opt_clip = _cb("clip-to-geometry : découpe le contenu de la fenêtre "
                              "selon son arrondi.")
        opts_form.addRow(QLabel("Découper selon la géométrie"), self._opt_clip)

        self._opt_floating = _cb("open-floating : ouvre la fenêtre en mode flottant.")
        opts_form.addRow(QLabel("Ouvrir en flottant"), self._opt_floating)

        self._opt_focused = QComboBox()
        self._opt_focused.addItems(["(inchangé)", "true", "false"])
        self._opt_focused.setToolTip(
            "open-focused : si la fenêtre prend le focus à l'ouverture.\n"
            "false : utile pour les notifications toast."
        )
        opts_form.addRow(QLabel("Focalisé à l'ouverture"), self._opt_focused)

        self._opt_maximized = _cb("open-maximized : ouvre la fenêtre maximisée.")
        opts_form.addRow(QLabel("Ouvrir maximisé"), self._opt_maximized)

        self._opt_fullscreen = _cb("open-fullscreen : ouvre la fenêtre en plein écran.")
        opts_form.addRow(QLabel("Ouvrir en plein écran"), self._opt_fullscreen)

        self._opt_opacity = QDoubleSpinBox()
        self._opt_opacity.setRange(0.0, 1.0)
        self._opt_opacity.setSingleStep(0.05)
        self._opt_opacity.setDecimals(2)
        self._opt_opacity.setValue(1.0)
        self._opt_opacity.setToolTip(
            "opacity : transparence de la fenêtre (0.0 = transparent, 1.0 = opaque).")
        opts_form.addRow(QLabel("Opacité (0.0–1.0)"), self._opt_opacity)

        self._opt_block_out = QComboBox()
        self._opt_block_out.addItems(["(aucun)", "screencast", "screen-capture"])
        self._opt_block_out.setToolTip(
            "block-out-from : masque le contenu de la fenêtre dans les captures.\n"
            "screencast : masqué dans les partages d'écran (OBS, etc.)\n"
            "screen-capture : masqué dans toutes les captures."
        )
        opts_form.addRow(QLabel("Masquer de la capture"), self._opt_block_out)

        self._opt_min_w = _sb(0, 7680, 0, "min-width : largeur minimale imposée (pixels).")
        self._opt_max_w = _sb(0, 7680, 0, "max-width : largeur maximale imposée.")
        self._opt_min_h = _sb(0, 4320, 0, "min-height : hauteur minimale imposée.")
        self._opt_max_h = _sb(0, 4320, 0, "max-height : hauteur maximale imposée.")
        opts_form.addRow(QLabel("Largeur min (0=ignoré)"), self._opt_min_w)
        opts_form.addRow(QLabel("Largeur max (0=ignoré)"), self._opt_max_w)
        opts_form.addRow(QLabel("Hauteur min (0=ignoré)"), self._opt_min_h)
        opts_form.addRow(QLabel("Hauteur max (0=ignoré)"), self._opt_max_h)

        self._opt_float_pos_x = QSpinBox()
        self._opt_float_pos_x.setRange(-9999, 9999)
        self._opt_float_pos_x.setPrefix("x = ")
        self._opt_float_pos_y = QSpinBox()
        self._opt_float_pos_y.setRange(-9999, 9999)
        self._opt_float_pos_y.setPrefix("y = ")
        self._opt_float_pos_anchor = QComboBox()
        self._opt_float_pos_anchor.addItems([
            "top-left", "top", "top-right",
            "left", "center", "right",
            "bottom-left", "bottom", "bottom-right",
        ])
        self._opt_float_pos_anchor.setToolTip("relative-to : point d'ancrage pour la position flottante.")

        pos_w = QWidget()
        pos_l = QHBoxLayout(pos_w)
        pos_l.setContentsMargins(0, 0, 0, 0)
        pos_l.addWidget(self._opt_float_pos_x)
        pos_l.addWidget(self._opt_float_pos_y)
        pos_l.addWidget(self._opt_float_pos_anchor)
        opts_form.addRow(QLabel("Position flottante"), pos_w)

        # Layer rule spécifique
        self._opt_place_backdrop = _cb(
            "place-within-backdrop : place la layer-surface derrière le fond d'écran."
        )
        opts_form.addRow(QLabel("Placer derrière le fond (layer)"), self._opt_place_backdrop)

        opts_w.setWidget(opts_inner)
        tabs.addTab(opts_w, "Options")
        layout.addWidget(tabs)

    # ── conditions ────────────────────────────────────────────────────────────

    def _kind(self) -> str:
        return self._rule.kind if self._rule else "window-rule"

    def _add_match(self):
        dlg = _CondDialog(self._kind(), parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            k, v = dlg.result_data()
            item = QListWidgetItem(f"{k} = {v}")
            item.setData(Qt.ItemDataRole.UserRole, (k, v))
            self._match_list.addItem(item)

    def _del_match(self):
        row = self._match_list.currentRow()
        if row >= 0:
            self._match_list.takeItem(row)

    def _add_excl(self):
        dlg = _CondDialog(self._kind(), parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            k, v = dlg.result_data()
            item = QListWidgetItem(f"{k} = {v}")
            item.setData(Qt.ItemDataRole.UserRole, (k, v))
            self._excl_list.addItem(item)

    def _del_excl(self):
        row = self._excl_list.currentRow()
        if row >= 0:
            self._excl_list.takeItem(row)

    # ── chargement / lecture ──────────────────────────────────────────────────

    def load(self, rule: RuleData):
        self._rule = rule

        self._match_list.clear()
        for k, v in rule.match:
            item = QListWidgetItem(f"{k} = {v}")
            item.setData(Qt.ItemDataRole.UserRole, (k, v))
            self._match_list.addItem(item)

        self._excl_list.clear()
        for k, v in rule.exclude:
            item = QListWidgetItem(f"{k} = {v}")
            item.setData(Qt.ItemDataRole.UserRole, (k, v))
            self._excl_list.addItem(item)

        opts = rule.options
        self._opt_radius.setValue(int(opts.get("geometry-corner-radius", 0)))
        self._opt_clip.setChecked(bool(opts.get("clip-to-geometry", False)))
        self._opt_floating.setChecked(bool(opts.get("open-floating", False)))
        self._opt_maximized.setChecked(bool(opts.get("open-maximized", False)))
        self._opt_fullscreen.setChecked(bool(opts.get("open-fullscreen", False)))

        of = opts.get("open-focused", None)
        self._opt_focused.setCurrentIndex(
            1 if of is True else (2 if of is False else 0)
        )

        self._opt_opacity.setValue(float(opts.get("opacity", 1.0)))

        bo = str(opts.get("block-out-from", ""))
        idx = self._opt_block_out.findText(bo)
        self._opt_block_out.setCurrentIndex(max(idx, 0))

        self._opt_min_w.setValue(int(opts.get("min-width", 0)))
        self._opt_max_w.setValue(int(opts.get("max-width", 0)))
        self._opt_min_h.setValue(int(opts.get("min-height", 0)))
        self._opt_max_h.setValue(int(opts.get("max-height", 0)))

        self._opt_place_backdrop.setChecked(
            bool(opts.get("place-within-backdrop", False))
        )

        dfp = opts.get("default-floating-position", "")
        if isinstance(dfp, tuple) and dfp[0] == "__props__":
            _, _, props = dfp
            self._opt_float_pos_x.setValue(int(props.get("x", 0)))
            self._opt_float_pos_y.setValue(int(props.get("y", 0)))
            anchor = str(props.get("relative-to", "top-left"))
            idx = self._opt_float_pos_anchor.findText(anchor)
            if idx >= 0:
                self._opt_float_pos_anchor.setCurrentIndex(idx)
        else:
            import re
            dfp_str = str(dfp)
            m = re.search(r"x=(-?\d+)", dfp_str)
            if m:
                self._opt_float_pos_x.setValue(int(m.group(1)))
            m = re.search(r"y=(-?\d+)", dfp_str)
            if m:
                self._opt_float_pos_y.setValue(int(m.group(1)))
            m = re.search(r"relative-to=([a-z-]+)", dfp_str)
            if m:
                idx = self._opt_float_pos_anchor.findText(m.group(1))
                if idx >= 0:
                    self._opt_float_pos_anchor.setCurrentIndex(idx)

    def collect(self) -> RuleData:
        r = copy.deepcopy(self._rule) if self._rule else RuleData()
        r.match = [
            self._match_list.item(i).data(Qt.ItemDataRole.UserRole)
            for i in range(self._match_list.count())
        ]
        r.exclude = [
            self._excl_list.item(i).data(Qt.ItemDataRole.UserRole)
            for i in range(self._excl_list.count())
        ]
        opts: dict = {}
        if self._opt_radius.value():
            opts["geometry-corner-radius"] = self._opt_radius.value()
        if self._opt_clip.isChecked():
            opts["clip-to-geometry"] = True
        if self._opt_floating.isChecked():
            opts["open-floating"] = True
        if self._opt_maximized.isChecked():
            opts["open-maximized"] = True
        if self._opt_fullscreen.isChecked():
            opts["open-fullscreen"] = True
        of_idx = self._opt_focused.currentIndex()
        if of_idx == 1:
            opts["open-focused"] = True
        elif of_idx == 2:
            opts["open-focused"] = False
        if self._opt_opacity.value() < 1.0:
            opts["opacity"] = round(self._opt_opacity.value(), 2)
        if self._opt_block_out.currentIndex() > 0:
            opts["block-out-from"] = self._opt_block_out.currentText()
        if self._opt_min_w.value():
            opts["min-width"] = self._opt_min_w.value()
        if self._opt_max_w.value():
            opts["max-width"] = self._opt_max_w.value()
        if self._opt_min_h.value():
            opts["min-height"] = self._opt_min_h.value()
        if self._opt_max_h.value():
            opts["max-height"] = self._opt_max_h.value()
        if self._opt_place_backdrop.isChecked():
            opts["place-within-backdrop"] = True
        x, y = self._opt_float_pos_x.value(), self._opt_float_pos_y.value()
        anchor = self._opt_float_pos_anchor.currentText()
        if x or y or anchor != "top-left":
            # Stocke comme tuple (__props__) pour générer: default-floating-position x=N y=N relative-to="anchor"
            opts["default-floating-position"] = ("__props__", [], {"x": x, "y": y, "relative-to": anchor})
        r.options = opts
        return r


# ─── Onglet principal ─────────────────────────────────────────────────────────

class RulesTab(BaseTab):

    def _build_ui(self):
        help_lbl = QLabel(
            "<b>Règles de fenêtre</b><br>"
            "Chaque règle s'applique aux fenêtres qui correspondent aux conditions <b>match</b> "
            "et ne correspondent pas aux conditions <b>exclude</b>.<br>"
            "Les propriétés acceptent des expressions régulières.<br>"
            "Les règles sont appliquées dans l'ordre — la dernière gagne en cas de conflit."
        )
        help_lbl.setWordWrap(True)
        help_lbl.setTextFormat(Qt.TextFormat.RichText)
        self._layout.addWidget(help_lbl)

        splitter = QSplitter(Qt.Orientation.Horizontal)

        # ── Liste de gauche ───────────────────────────────────────────────────
        left = QWidget()
        left_v = QVBoxLayout(left)
        left_v.setContentsMargins(0, 0, 0, 0)

        self._rule_list = QListWidget()
        self._rule_list.setMinimumWidth(260)
        self._rule_list.currentRowChanged.connect(self._on_select)
        left_v.addWidget(self._rule_list)

        btn_row = QHBoxLayout()
        btn_add = QPushButton("+ Nouvelle règle")
        btn_add.clicked.connect(self._add_rule)
        btn_row.addWidget(btn_add)

        btn_preset = QPushButton("📋 Modèle")
        btn_preset.setToolTip("Charger une règle prédéfinie couramment utilisée")
        btn_preset.clicked.connect(self._load_preset)
        btn_row.addWidget(btn_preset)
        left_v.addLayout(btn_row)

        btn_row2 = QHBoxLayout()
        btn_dup = QPushButton("⎘ Dupliquer")
        btn_dup.clicked.connect(self._duplicate)
        btn_row2.addWidget(btn_dup)
        btn_del = QPushButton("✕ Supprimer")
        btn_del.clicked.connect(self._delete)
        btn_row2.addWidget(btn_del)
        left_v.addLayout(btn_row2)

        splitter.addWidget(left)

        # ── Éditeur de droite ─────────────────────────────────────────────────
        right = QWidget()
        right_v = QVBoxLayout(right)
        right_v.setContentsMargins(8, 0, 0, 0)

        self._editor = RuleEditor()
        self._editor.setEnabled(False)
        right_v.addWidget(self._editor)

        btn_save_rule = QPushButton("✓ Appliquer les modifications de cette règle")
        btn_save_rule.clicked.connect(self._save_current_rule)
        right_v.addWidget(btn_save_rule)

        splitter.addWidget(right)
        splitter.setStretchFactor(1, 2)
        self._layout.addWidget(splitter)

        self._rules: list[RuleData] = []
        self._current_idx = -1

    # ── sélection ─────────────────────────────────────────────────────────────

    def _on_select(self, row: int):
        self._current_idx = row
        if 0 <= row < len(self._rules):
            self._editor.setEnabled(True)
            self._editor.load(self._rules[row])
        else:
            self._editor.setEnabled(False)

    def _refresh_list(self):
        self._rule_list.clear()
        for r in self._rules:
            self._rule_list.addItem(r.summary())

    # ── actions ───────────────────────────────────────────────────────────────

    def _add_rule(self):
        r = RuleData()
        self._rules.append(r)
        self._refresh_list()
        self._rule_list.setCurrentRow(len(self._rules) - 1)

    def _load_preset(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Choisir un modèle de règle")
        layout = QVBoxLayout(dlg)
        lst = QListWidget()
        for p in _PRESETS:
            lst.addItem(p["label"])
        layout.addWidget(lst)
        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(dlg.accept)
        btns.rejected.connect(dlg.reject)
        layout.addWidget(btns)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            row = lst.currentRow()
            if 0 <= row < len(_PRESETS):
                p = _PRESETS[row]
                r = RuleData()
                r.match = list(p["match"])
                r.exclude = list(p["exclude"])
                r.options = dict(p["options"])
                self._rules.append(r)
                self._refresh_list()
                self._rule_list.setCurrentRow(len(self._rules) - 1)

    def _duplicate(self):
        idx = self._current_idx
        if 0 <= idx < len(self._rules):
            self._rules.insert(idx + 1, copy.deepcopy(self._rules[idx]))
            self._refresh_list()
            self._rule_list.setCurrentRow(idx + 1)

    def _delete(self):
        idx = self._current_idx
        if 0 <= idx < len(self._rules):
            self._rules.pop(idx)
            self._refresh_list()
            self._current_idx = -1

    def _save_current_rule(self):
        idx = self._current_idx
        if 0 <= idx < len(self._rules):
            self._rules[idx] = self._editor.collect()
            self._refresh_list()
            self._rule_list.setCurrentRow(idx)

    # ── données ───────────────────────────────────────────────────────────────

    def load(self, nodes):
        self._rules.clear()
        for node in nodes:
            if node.name in ("window-rule", "layer-rule"):
                self._rules.append(RuleData.from_node(node))
        self._refresh_list()

    def to_kdl(self) -> str:
        parts = [r.to_kdl() for r in self._rules]
        return "\n\n".join(parts) + ("\n" if parts else "")
