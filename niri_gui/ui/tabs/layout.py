"""
Onglet Disposition — layout des fenêtres Niri.
"""

from PyQt6.QtWidgets import (
    QGroupBox, QFormLayout, QVBoxLayout, QHBoxLayout, QWidget,
    QSpinBox, QDoubleSpinBox, QComboBox, QCheckBox, QLabel,
    QListWidget, QListWidgetItem, QPushButton, QFrame,
    QDialog, QDialogButtonBox, QRadioButton, QButtonGroup,
)
from PyQt6.QtCore import Qt

from niri_gui.ui.tabs.base import BaseTab


def _lbl(text: str, tip: str = "") -> QLabel:
    l = QLabel(text)
    if tip:
        l.setToolTip(tip)
    return l


def _grp(title: str) -> tuple[QGroupBox, QFormLayout]:
    g = QGroupBox(title)
    f = QFormLayout(g)
    return g, f


# ─── Widget largeur de colonne (preset-column-widths) ─────────────────────────

class _WidthDialog(QDialog):
    def __init__(self, value: str = "", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Largeur de colonne")
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self._type = QComboBox()
        self._type.addItems(["Proportion (fraction de l'écran)", "Fixe (pixels)"])
        self._type.currentIndexChanged.connect(self._on_type)
        form.addRow("Type :", self._type)

        self._proportion = QDoubleSpinBox()
        self._proportion.setRange(0.01, 1.0)
        self._proportion.setSingleStep(0.05)
        self._proportion.setDecimals(5)
        self._proportion.setValue(0.5)
        self._proportion.setToolTip(
            "Proportion de la largeur totale de l'écran.\n"
            "0.33333 ≈ 1/3  |  0.5 = 1/2  |  0.66667 ≈ 2/3  |  1.0 = plein écran"
        )
        form.addRow("Proportion :", self._proportion)

        self._fixed = QSpinBox()
        self._fixed.setRange(1, 7680)
        self._fixed.setSuffix(" px")
        self._fixed.setValue(800)
        self._fixed.setToolTip("Largeur fixe en pixels.")
        form.addRow("Largeur fixe :", self._fixed)

        layout.addLayout(form)

        # Pré-remplir
        if value.startswith("fixed:"):
            self._type.setCurrentIndex(1)
            try:
                self._fixed.setValue(int(value.split(":")[1]))
            except ValueError:
                pass
        elif value:
            self._type.setCurrentIndex(0)
            try:
                self._proportion.setValue(float(value))
            except ValueError:
                pass

        self._on_type(self._type.currentIndex())

        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def _on_type(self, idx: int):
        self._proportion.setEnabled(idx == 0)
        self._fixed.setEnabled(idx == 1)

    def result_value(self) -> str:
        if self._type.currentIndex() == 0:
            return str(self._proportion.value())
        return f"fixed:{self._fixed.value()}"

    def result_kdl(self) -> str:
        if self._type.currentIndex() == 0:
            return f"proportion {self._proportion.value()}"
        return f"fixed {self._fixed.value()}"


class LayoutTab(BaseTab):

    def _build_ui(self):
        # ── Général ───────────────────────────────────────────────────────────
        gen_grp, gen_form = _grp("Général")

        self._gaps = QSpinBox()
        self._gaps.setRange(0, 200)
        self._gaps.setSuffix(" px")
        self._gaps.setValue(16)
        self._gaps.setToolTip(
            "Espace entre les fenêtres et le bord de l'écran (en pixels)."
        )
        gen_form.addRow(_lbl("Espacement (gaps)"), self._gaps)

        self._center_col = QComboBox()
        self._center_col.addItems(["never", "always", "on-overflow"])
        self._center_col.setToolTip(
            "Centrage automatique de la colonne active :\n"
            "never : jamais\n"
            "always : toujours (recadre l'écran)\n"
            "on-overflow : uniquement si la colonne dépasse la largeur visible"
        )
        gen_form.addRow(_lbl("Centrer la colonne active"), self._center_col)

        self._bg_color = QComboBox()
        self._bg_color.setEditable(True)
        self._bg_color.addItems(["transparent", "#000000", "#1e1e2e", "#0d1117"])
        self._bg_color.setToolTip(
            "Couleur de fond de l'espace de travail.\n"
            "Utilisez 'transparent' si votre shell/compositor gère le fond d'écran.\n"
            "Format : nom CSS ou #RRGGBB ou #RRGGBBAA"
        )
        gen_form.addRow(_lbl("Couleur de fond"), self._bg_color)

        self._always_center_single = QCheckBox("Toujours centrer si une seule colonne")
        self._always_center_single.setToolTip(
            "always-center-single-column : centre automatiquement la colonne "
            "quand elle est seule dans l'espace de travail."
        )
        gen_form.addRow(self._always_center_single)

        self._layout.addWidget(gen_grp)

        # ── Largeurs prédéfinies ───────────────────────────────────────────────
        pw_grp = QGroupBox("Largeurs prédéfinies (preset-column-widths)")
        pw_grp.setToolTip(
            "Liste des largeurs proposées lors du cycle Mod+R.\n"
            "Chaque entrée est soit une proportion (ex: 0.5 = 50%) soit une taille fixe en pixels."
        )
        pw_vbox = QVBoxLayout(pw_grp)

        self._widths_list = QListWidget()
        self._widths_list.setMaximumHeight(120)
        pw_vbox.addWidget(self._widths_list)

        w_btns = QHBoxLayout()
        btn_add_w = QPushButton("+ Ajouter")
        btn_add_w.clicked.connect(self._add_width)
        w_btns.addWidget(btn_add_w)
        btn_edit_w = QPushButton("✏ Modifier")
        btn_edit_w.clicked.connect(self._edit_width)
        w_btns.addWidget(btn_edit_w)
        btn_del_w = QPushButton("✕ Supprimer")
        btn_del_w.clicked.connect(self._del_width)
        w_btns.addWidget(btn_del_w)
        w_btns.addStretch()
        pw_vbox.addLayout(w_btns)

        self._layout.addWidget(pw_grp)

        # ── Marges (struts) ───────────────────────────────────────────────────
        struts_grp, struts_form = _grp("Marges réservées (struts)")
        struts_grp.setToolTip(
            "Espace réservé aux bords de l'écran, en pixels.\n"
            "Utile si votre barre système n'est pas gérée comme une layer-shell."
        )

        struts_w = QWidget()
        struts_l = QHBoxLayout(struts_w)
        struts_l.setContentsMargins(0, 0, 0, 0)

        for name, attr in [("Haut", "_strut_top"), ("Bas", "_strut_bottom"),
                            ("Gauche", "_strut_left"), ("Droite", "_strut_right")]:
            sb = QSpinBox()
            sb.setRange(0, 500)
            sb.setSuffix(" px")
            sb.setPrefix(f"{name} : ")
            setattr(self, attr, sb)
            struts_l.addWidget(sb)

        struts_form.addRow(struts_w)
        self._layout.addWidget(struts_grp)

        # ── Focus ring ────────────────────────────────────────────────────────
        fr_grp, fr_form = _grp("Anneau de focus (focus-ring)")
        fr_grp.setToolTip(
            "Contour coloré autour de la fenêtre active.\n"
            "Ne nécessite pas de décoration de fenêtre."
        )

        self._fr_off = QCheckBox("Désactiver le focus ring")
        self._fr_off.setToolTip("Supprime le contour de focus.")
        fr_form.addRow(self._fr_off)

        self._fr_width = QSpinBox()
        self._fr_width.setRange(1, 20)
        self._fr_width.setSuffix(" px")
        self._fr_width.setValue(4)
        self._fr_width.setToolTip("Épaisseur du contour de focus en pixels.")
        fr_form.addRow(_lbl("Épaisseur"), self._fr_width)

        self._fr_active = QComboBox()
        self._fr_active.setEditable(True)
        self._fr_active.addItems(["#7fc8ff", "#5e81ac", "#a6e3a1", "#cba6f7"])
        self._fr_active.setToolTip("Couleur du focus ring pour la fenêtre active.\nFormat : #RRGGBB ou #RRGGBBAA")
        fr_form.addRow(_lbl("Couleur active"), self._fr_active)

        self._fr_inactive = QComboBox()
        self._fr_inactive.setEditable(True)
        self._fr_inactive.addItems(["#505050", "#3b4252", "#45475a", "#313244"])
        self._fr_inactive.setToolTip("Couleur du focus ring pour les fenêtres inactives.")
        fr_form.addRow(_lbl("Couleur inactive"), self._fr_inactive)

        self._layout.addWidget(fr_grp)

        # ── Bordure ───────────────────────────────────────────────────────────
        brd_grp, brd_form = _grp("Bordure (border)")
        brd_grp.setToolTip(
            "Bordure affichée autour de toutes les fenêtres (actives et inactives).\n"
            "Distincte du focus ring."
        )

        self._brd_off = QCheckBox("Désactiver la bordure")
        brd_form.addRow(self._brd_off)

        self._brd_width = QSpinBox()
        self._brd_width.setRange(1, 20)
        self._brd_width.setSuffix(" px")
        self._brd_width.setValue(4)
        brd_form.addRow(_lbl("Épaisseur"), self._brd_width)

        self._brd_active = QComboBox()
        self._brd_active.setEditable(True)
        self._brd_active.addItems(["#ffc87f", "#ebcb8b", "#f38ba8"])
        brd_form.addRow(_lbl("Couleur active"), self._brd_active)

        self._brd_inactive = QComboBox()
        self._brd_inactive.setEditable(True)
        self._brd_inactive.addItems(["#505050", "#3b4252", "#45475a"])
        brd_form.addRow(_lbl("Couleur inactive"), self._brd_inactive)

        self._layout.addWidget(brd_grp)

        # ── Ombre ─────────────────────────────────────────────────────────────
        shd_grp, shd_form = _grp("Ombre (shadow)")
        shd_grp.setToolTip("Ombre portée sous les fenêtres.")

        self._shd_on = QCheckBox("Activer l'ombre")
        shd_form.addRow(self._shd_on)

        self._shd_softness = QSpinBox()
        self._shd_softness.setRange(0, 200)
        self._shd_softness.setValue(30)
        self._shd_softness.setToolTip("Flou de l'ombre (plus la valeur est grande, plus l'ombre est douce).")
        shd_form.addRow(_lbl("Douceur (softness)"), self._shd_softness)

        self._shd_spread = QSpinBox()
        self._shd_spread.setRange(-50, 100)
        self._shd_spread.setValue(5)
        self._shd_spread.setToolTip("Extension de l'ombre au-delà de la fenêtre (px).")
        shd_form.addRow(_lbl("Extension (spread)"), self._shd_spread)

        off_w = QWidget()
        off_l = QHBoxLayout(off_w)
        off_l.setContentsMargins(0, 0, 0, 0)

        self._shd_off_x = QSpinBox()
        self._shd_off_x.setRange(-100, 100)
        self._shd_off_x.setPrefix("x = ")
        self._shd_off_x.setToolTip("Décalage horizontal de l'ombre (px).")
        off_l.addWidget(self._shd_off_x)

        self._shd_off_y = QSpinBox()
        self._shd_off_y.setRange(-100, 100)
        self._shd_off_y.setPrefix("y = ")
        self._shd_off_y.setValue(5)
        self._shd_off_y.setToolTip("Décalage vertical de l'ombre (px).")
        off_l.addWidget(self._shd_off_y)
        off_l.addStretch()

        shd_form.addRow(_lbl("Décalage"), off_w)

        self._shd_color = QComboBox()
        self._shd_color.setEditable(True)
        self._shd_color.addItems(["#00000080", "#0007", "#00000066"])
        self._shd_color.setToolTip("Couleur de l'ombre. Format : #RRGGBBAA ou #RGBA")
        shd_form.addRow(_lbl("Couleur"), self._shd_color)

        self._layout.addWidget(shd_grp)

    # ── largeurs prédéfinies ──────────────────────────────────────────────────

    def _add_width(self):
        dlg = _WidthDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            v = dlg.result_value()
            item = QListWidgetItem(dlg.result_kdl())
            item.setData(Qt.ItemDataRole.UserRole, v)
            self._widths_list.addItem(item)

    def _edit_width(self):
        row = self._widths_list.currentRow()
        if row < 0:
            return
        item = self._widths_list.item(row)
        v = item.data(Qt.ItemDataRole.UserRole)
        dlg = _WidthDialog(v, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            v = dlg.result_value()
            item.setText(dlg.result_kdl())
            item.setData(Qt.ItemDataRole.UserRole, v)

    def _del_width(self):
        row = self._widths_list.currentRow()
        if row >= 0:
            self._widths_list.takeItem(row)

    # ── données ───────────────────────────────────────────────────────────────

    def load(self, nodes):
        lay = self._find(nodes, "layout")
        if lay is None:
            return

        g = lay.child("gaps")
        if g:
            self._gaps.setValue(int(g.first_arg(16)))

        cfc = lay.child("center-focused-column")
        if cfc:
            idx = self._center_col.findText(str(cfc.first_arg("never")))
            if idx >= 0:
                self._center_col.setCurrentIndex(idx)

        bg = lay.child("background-color")
        if bg:
            self._bg_color.setCurrentText(str(bg.first_arg("transparent")))

        self._always_center_single.setChecked(lay.has_child("always-center-single-column"))

        # Largeurs
        pw = lay.child("preset-column-widths")
        if pw and pw.children:
            self._widths_list.clear()
            for c in pw.children:
                if c.name == "proportion" and c.args:
                    v = str(c.first_arg(0.5))
                    item = QListWidgetItem(f"proportion {v}")
                    item.setData(Qt.ItemDataRole.UserRole, v)
                    self._widths_list.addItem(item)
                elif c.name == "fixed" and c.args:
                    v = f"fixed:{c.first_arg(800)}"
                    item = QListWidgetItem(f"fixed {c.first_arg(800)}")
                    item.setData(Qt.ItemDataRole.UserRole, v)
                    self._widths_list.addItem(item)

        # Struts
        struts = lay.child("struts")
        if struts:
            self._strut_top.setValue(int(struts.prop("top", 0)))
            self._strut_bottom.setValue(int(struts.prop("bottom", 0)))
            self._strut_left.setValue(int(struts.prop("left", 0)))
            self._strut_right.setValue(int(struts.prop("right", 0)))

        # Focus ring
        fr = lay.child("focus-ring")
        if fr:
            self._fr_off.setChecked(fr.has_child("off"))
            w = fr.child("width")
            if w:
                self._fr_width.setValue(int(w.first_arg(4)))
            ac = fr.child("active-color")
            if ac:
                self._fr_active.setCurrentText(str(ac.first_arg("#7fc8ff")))
            ic = fr.child("inactive-color")
            if ic:
                self._fr_inactive.setCurrentText(str(ic.first_arg("#505050")))

        # Border
        brd = lay.child("border")
        if brd:
            self._brd_off.setChecked(brd.has_child("off"))
            w = brd.child("width")
            if w:
                self._brd_width.setValue(int(w.first_arg(4)))
            ac = brd.child("active-color")
            if ac:
                self._brd_active.setCurrentText(str(ac.first_arg("#ffc87f")))
            ic = brd.child("inactive-color")
            if ic:
                self._brd_inactive.setCurrentText(str(ic.first_arg("#505050")))

        # Shadow
        shd = lay.child("shadow")
        if shd:
            self._shd_on.setChecked(shd.has_child("on"))
            soft = shd.child("softness")
            if soft:
                self._shd_softness.setValue(int(soft.first_arg(30)))
            spr = shd.child("spread")
            if spr:
                self._shd_spread.setValue(int(spr.first_arg(5)))
            off = shd.child("offset")
            if off:
                self._shd_off_x.setValue(int(off.prop("x", 0)))
                self._shd_off_y.setValue(int(off.prop("y", 5)))
            clr = shd.child("color")
            if clr:
                self._shd_color.setCurrentText(str(clr.first_arg("#00000080")))

    def to_kdl(self) -> str:
        lines = ["layout {"]
        lines.append(f"    gaps {self._gaps.value()}")
        lines.append(f'    center-focused-column "{self._center_col.currentText()}"')
        lines.append(f'    background-color "{self._bg_color.currentText()}"')
        if self._always_center_single.isChecked():
            lines.append("    always-center-single-column")

        # Largeurs
        lines.append("    preset-column-widths {")
        for i in range(self._widths_list.count()):
            lines.append(f"        {self._widths_list.item(i).text()}")
        lines.append("    }")

        # Struts
        st, sb = self._strut_top.value(), self._strut_bottom.value()
        sl, sr = self._strut_left.value(), self._strut_right.value()
        if any([st, sb, sl, sr]):
            strut_parts = []
            if st:
                strut_parts.append(f"top={st}")
            if sb:
                strut_parts.append(f"bottom={sb}")
            if sl:
                strut_parts.append(f"left={sl}")
            if sr:
                strut_parts.append(f"right={sr}")
            lines.append(f"    struts {{ {' '.join(strut_parts)} }}")
        else:
            lines.append("    struts {}")

        # Focus ring
        lines.append("    focus-ring {")
        if self._fr_off.isChecked():
            lines.append("        off")
        else:
            lines.append(f"        width {self._fr_width.value()}")
            lines.append(f'        active-color "{self._fr_active.currentText()}"')
            lines.append(f'        inactive-color "{self._fr_inactive.currentText()}"')
        lines.append("    }")

        # Border
        lines.append("    border {")
        if self._brd_off.isChecked():
            lines.append("        off")
        else:
            lines.append(f"        width {self._brd_width.value()}")
            lines.append(f'        active-color "{self._brd_active.currentText()}"')
            lines.append(f'        inactive-color "{self._brd_inactive.currentText()}"')
        lines.append("    }")

        # Shadow
        lines.append("    shadow {")
        if self._shd_on.isChecked():
            lines.append("        on")
        lines.append(f"        softness {self._shd_softness.value()}")
        lines.append(f"        spread {self._shd_spread.value()}")
        lines.append(f"        offset x={self._shd_off_x.value()} y={self._shd_off_y.value()}")
        lines.append(f'        color "{self._shd_color.currentText()}"')
        lines.append("    }")

        lines.append("}")
        return "\n".join(lines) + "\n"
