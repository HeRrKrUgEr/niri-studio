"""
Onglet Animations — contrôle les animations de Niri.
"""

from PyQt6.QtWidgets import (
    QGroupBox, QFormLayout, QComboBox, QDoubleSpinBox,
    QSpinBox, QLabel, QHBoxLayout, QWidget, QCheckBox,
)
from PyQt6.QtCore import Qt

from niri_gui.ui.tabs.base import BaseTab

# Animations disponibles dans Niri
_ANIM_KEYS = [
    ("workspace-switch",              "Transition d'espace de travail"),
    ("window-open",                   "Ouverture de fenêtre"),
    ("window-close",                  "Fermeture de fenêtre"),
    ("window-movement",               "Déplacement de fenêtre"),
    ("window-resize",                 "Redimensionnement de fenêtre"),
    ("horizontal-view-movement",      "Défilement horizontal"),
    ("config-notification-open-close","Notification de config"),
    ("screenshot-ui-open",            "Ouverture de l'UI capture"),
    ("overview-open-close",           "Ouverture/fermeture overview"),
]

_CURVES = [
    "ease-out-expo", "ease-out-cubic", "ease-out-quad",
    "ease-in-cubic", "ease-in-out-cubic", "linear",
]

_HELP = {
    "type": (
        "Type d'animation :\n"
        "• Spring (ressort) : animation physique — plus naturelle, "
        "s'adapte à la vitesse du mouvement.\n"
        "• Easing (courbe) : durée fixe + courbe prédéfinie.\n"
        "• Désactivée : l'animation est supprimée."
    ),
    "damping-ratio": (
        "Taux d'amortissement du ressort (0.0 – 2.0).\n"
        "< 1.0 : sous-amorti (rebond)  |  1.0 : critique (plus rapide sans rebond)  |  > 1.0 : sur-amorti."
    ),
    "stiffness": (
        "Rigidité du ressort (100 – 5000).\n"
        "Plus la valeur est élevée, plus l'animation est rapide."
    ),
    "epsilon": (
        "Seuil d'arrêt du ressort (typiquement 0.0001 – 0.01).\n"
        "Valeur très faible = animation se termine avec précision."
    ),
    "duration-ms": "Durée de l'animation en millisecondes.",
    "curve": "Courbe d'accélération pour les animations de type Easing.",
}


class _AnimRow(QWidget):
    """Un widget représentant une animation individuelle."""

    def __init__(self, key: str, label: str, parent=None):
        super().__init__(parent)
        self.anim_key = key

        layout = QFormLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Activer / type
        self._type = QComboBox()
        self._type.addItems(["Spring (ressort)", "Easing (courbe)", "Désactivée"])
        self._type.setToolTip(_HELP["type"])
        self._type.currentIndexChanged.connect(self._on_type_changed)
        layout.addRow(self._lbl("Type"), self._type)

        # ── Spring ────────────────────────────────────────────────────────────
        self._spring_w = QWidget()
        sp_layout = QFormLayout(self._spring_w)
        sp_layout.setContentsMargins(0, 0, 0, 0)

        self._damping = QDoubleSpinBox()
        self._damping.setRange(0.01, 5.0)
        self._damping.setSingleStep(0.05)
        self._damping.setDecimals(4)
        self._damping.setValue(1.0)
        self._damping.setToolTip(_HELP["damping-ratio"])
        sp_layout.addRow(self._lbl("Amortissement (damping-ratio)"), self._damping)

        self._stiffness = QSpinBox()
        self._stiffness.setRange(10, 10000)
        self._stiffness.setSingleStep(50)
        self._stiffness.setValue(800)
        self._stiffness.setToolTip(_HELP["stiffness"])
        sp_layout.addRow(self._lbl("Rigidité (stiffness)"), self._stiffness)

        self._epsilon = QDoubleSpinBox()
        self._epsilon.setRange(0.00001, 1.0)
        self._epsilon.setSingleStep(0.0001)
        self._epsilon.setDecimals(6)
        self._epsilon.setValue(0.0001)
        self._epsilon.setToolTip(_HELP["epsilon"])
        sp_layout.addRow(self._lbl("Seuil (epsilon)"), self._epsilon)
        layout.addRow(self._spring_w)

        # ── Easing ────────────────────────────────────────────────────────────
        self._easing_w = QWidget()
        ea_layout = QFormLayout(self._easing_w)
        ea_layout.setContentsMargins(0, 0, 0, 0)

        self._duration = QSpinBox()
        self._duration.setRange(1, 5000)
        self._duration.setSingleStep(10)
        self._duration.setValue(200)
        self._duration.setSuffix(" ms")
        self._duration.setToolTip(_HELP["duration-ms"])
        ea_layout.addRow(self._lbl("Durée"), self._duration)

        self._curve = QComboBox()
        self._curve.addItems(_CURVES)
        self._curve.setToolTip(_HELP["curve"])
        ea_layout.addRow(self._lbl("Courbe"), self._curve)
        layout.addRow(self._easing_w)

        self._on_type_changed(0)

    # ── helpers ───────────────────────────────────────────────────────────────

    @staticmethod
    def _lbl(text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setMinimumWidth(240)
        return lbl

    def _on_type_changed(self, idx: int):
        self._spring_w.setVisible(idx == 0)
        self._easing_w.setVisible(idx == 1)

    # ── données ───────────────────────────────────────────────────────────────

    def load_node(self, node):
        """Charge depuis un KDLNode enfant de animations{}."""
        if node is None:
            return
        if node.has_child("off"):
            self._type.setCurrentIndex(2)
            return
        spring = node.child("spring")
        if spring:
            self._type.setCurrentIndex(0)
            self._damping.setValue(float(spring.prop("damping-ratio", 1.0)))
            self._stiffness.setValue(int(spring.prop("stiffness", 800)))
            self._epsilon.setValue(float(spring.prop("epsilon", 0.0001)))
            return
        dur = node.child("duration-ms")
        if dur:
            self._type.setCurrentIndex(1)
            self._duration.setValue(int(dur.first_arg(200)))
            crv = node.child("curve")
            if crv:
                idx = self._curve.findText(str(crv.first_arg("")))
                if idx >= 0:
                    self._curve.setCurrentIndex(idx)

    def to_kdl_block(self, indent: str = "    ") -> str:
        i2 = indent + "    "
        typ = self._type.currentIndex()
        lines = [f"{indent}{self.anim_key} {{"]
        if typ == 0:
            lines.append(
                f"{i2}spring damping-ratio={self._damping.value()}"
                f" stiffness={self._stiffness.value()}"
                f" epsilon={self._epsilon.value()}"
            )
        elif typ == 1:
            lines.append(f"{i2}duration-ms {self._duration.value()}")
            lines.append(f'{i2}curve "{self._curve.currentText()}"')
        else:
            lines.append(f"{i2}off")
        lines.append(f"{indent}}}")
        return "\n".join(lines)


class AnimationTab(BaseTab):

    def _build_ui(self):
        grp = QGroupBox("Animations")
        grp.setToolTip(
            "Niri prend en charge deux types d'animations :\n"
            "• Spring (ressort) : anime selon des paramètres physiques.\n"
            "• Easing (courbe) : anime sur une durée fixe avec une courbe d'accélération."
        )
        form = QFormLayout(grp)
        self._rows: dict[str, _AnimRow] = {}
        for key, label in _ANIM_KEYS:
            row = _AnimRow(key, label)
            form.addRow(QLabel(f"<b>{label}</b>"))
            form.addRow(row)
            form.addRow(QLabel(""))  # séparateur visuel
            self._rows[key] = row
        self._layout.addWidget(grp)

    def load(self, nodes):
        anim_node = self._find(nodes, "animations")
        if anim_node is None:
            return
        for key, row in self._rows.items():
            child = anim_node.child(key)
            row.load_node(child)

    def to_kdl(self) -> str:
        lines = ["animations {"]
        for key, row in self._rows.items():
            lines.append(row.to_kdl_block("    "))
        lines.append("}")
        return "\n".join(lines) + "\n"
