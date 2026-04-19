"""
Onglet Affichage — gestion multi-moniteurs.
"""

import re
from PyQt6.QtWidgets import (
    QGroupBox, QFormLayout, QVBoxLayout, QHBoxLayout, QWidget,
    QPushButton, QCheckBox, QComboBox, QDoubleSpinBox, QSpinBox,
    QLabel, QScrollArea, QFrame, QDialog, QDialogButtonBox, QLineEdit,
)
from PyQt6.QtCore import Qt

from niri_gui.ui.tabs.base import BaseTab

_TRANSFORMS = [
    "normal", "90", "180", "270",
    "flipped", "flipped-90", "flipped-180", "flipped-270",
]

_HELP = {
    "enabled":   "Active ou désactive la configuration de ce moniteur.\n"
                 "Désactivé (/-) : Niri utilise les paramètres par défaut pour cet écran.",
    "mode":      "Résolution et taux de rafraîchissement.\n"
                 "Format : LARGEURxHAUTEUR@HZ  (ex: 1920x1080@60.000)\n"
                 "Laissez vide pour utiliser le mode préféré automatiquement.",
    "scale":     "Facteur de mise à l'échelle (HiDPI).\n"
                 "1.0 = pas de mise à l'échelle  |  2.0 = double (pour les écrans 4K).\n"
                 "Des valeurs fractionnaires sont supportées (ex: 1.5, 1.25).",
    "pos_x":     "Position logique horizontale de l'écran (en pixels).\n"
                 "Définit comment les moniteurs sont disposés les uns par rapport aux autres.",
    "pos_y":     "Position logique verticale de l'écran (en pixels).",
    "transform": "Rotation/miroir de l'image.\n"
                 "normal : pas de transformation\n"
                 "90/180/270 : rotation dans le sens horaire\n"
                 "flipped : miroir horizontal\n"
                 "flipped-90/180/270 : miroir + rotation",
    "vrr":       "Variable Refresh Rate (VRR / FreeSync / G-Sync).\n"
                 "Réduit les déchirures d'image en synchronisant le taux de rafraîchissement "
                 "avec le GPU.\n"
                 "• Toujours activé : active le VRR en permanence.\n"
                 "• À la demande : active le VRR uniquement pour les apps qui le demandent.",
}


class OutputCard(QGroupBox):
    """Carte de configuration d'un moniteur."""

    def __init__(self, connector: str, description: str, modes: list[str],
                 vrr_supported: bool, parent=None):
        title = f"{connector}  —  {description}"
        super().__init__(title, parent)
        self.connector = connector
        self.setCheckable(False)

        form = QFormLayout(self)

        # Activer
        self._enabled = QCheckBox("Activer cette configuration")
        self._enabled.setToolTip(_HELP["enabled"])
        self._enabled.setChecked(True)
        form.addRow(self._enabled)

        # Mode
        self._mode = QComboBox()
        self._mode.setEditable(True)
        self._mode.setToolTip(_HELP["mode"])
        self._mode.addItem("(mode préféré automatique)")
        for m in modes:
            self._mode.addItem(m)
        form.addRow(self._lbl("Mode (résolution@Hz)"), self._mode)

        # Scale
        self._scale = QDoubleSpinBox()
        self._scale.setRange(0.25, 4.0)
        self._scale.setSingleStep(0.25)
        self._scale.setDecimals(2)
        self._scale.setValue(1.0)
        self._scale.setToolTip(_HELP["scale"])
        form.addRow(self._lbl("Mise à l'échelle (scale)"), self._scale)

        # Position
        pos_w = QWidget()
        pos_l = QHBoxLayout(pos_w)
        pos_l.setContentsMargins(0, 0, 0, 0)

        self._pos_x = QSpinBox()
        self._pos_x.setRange(-32768, 32767)
        self._pos_x.setPrefix("x = ")
        self._pos_x.setToolTip(_HELP["pos_x"])
        pos_l.addWidget(self._pos_x)

        self._pos_y = QSpinBox()
        self._pos_y.setRange(-32768, 32767)
        self._pos_y.setPrefix("y = ")
        self._pos_y.setToolTip(_HELP["pos_y"])
        pos_l.addWidget(self._pos_y)
        pos_l.addStretch()

        form.addRow(self._lbl("Position logique"), pos_w)

        # Transform
        self._transform = QComboBox()
        self._transform.addItems(_TRANSFORMS)
        self._transform.setToolTip(_HELP["transform"])
        form.addRow(self._lbl("Transformation"), self._transform)

        # VRR
        if vrr_supported:
            self._vrr = QComboBox()
            self._vrr.addItems(["Désactivé", "Toujours activé", "À la demande (on-demand)"])
            self._vrr.setToolTip(_HELP["vrr"])
            form.addRow(self._lbl("Adaptive Refresh Rate (VRR)"), self._vrr)
        else:
            self._vrr = None
            lbl = QLabel("Non supporté par ce moniteur")
            lbl.setStyleSheet("color: gray;")
            form.addRow(self._lbl("Adaptive Refresh Rate (VRR)"), lbl)

    @staticmethod
    def _lbl(text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setMinimumWidth(220)
        return lbl

    # ── chargement depuis KDL ─────────────────────────────────────────────────

    def load_from_node(self, node):
        """node est un KDLNode output{} (disabled = /- prefix)."""
        self._enabled.setChecked(not node.disabled)

        mode_node = node.child("mode")
        if mode_node and mode_node.args:
            mode_str = str(mode_node.first_arg(""))
            idx = self._mode.findText(mode_str)
            if idx >= 0:
                self._mode.setCurrentIndex(idx)
            else:
                self._mode.setCurrentText(mode_str)
        else:
            self._mode.setCurrentIndex(0)

        scale_node = node.child("scale")
        if scale_node and scale_node.args:
            self._scale.setValue(float(scale_node.first_arg(1.0)))

        pos_node = node.child("position")
        if pos_node:
            self._pos_x.setValue(int(pos_node.prop("x", 0)))
            self._pos_y.setValue(int(pos_node.prop("y", 0)))

        tr_node = node.child("transform")
        if tr_node and tr_node.args:
            tr = str(tr_node.first_arg("normal"))
            idx = self._transform.findText(tr)
            if idx >= 0:
                self._transform.setCurrentIndex(idx)

        if self._vrr is not None:
            vrr_node = node.child("variable-refresh-rate")
            if vrr_node:
                if vrr_node.first_arg("") == "on-demand":
                    self._vrr.setCurrentIndex(2)
                else:
                    self._vrr.setCurrentIndex(1)
            else:
                self._vrr.setCurrentIndex(0)

    # ── génération KDL ────────────────────────────────────────────────────────

    def to_kdl(self) -> str:
        prefix = "" if self._enabled.isChecked() else "/- "
        safe_conn = self.connector.replace('"', '\\"')
        lines = [f'{prefix}output "{safe_conn}" {{']

        mode_txt = self._mode.currentText()
        if mode_txt and mode_txt != "(mode préféré automatique)":
            lines.append(f'    mode "{mode_txt}"')

        lines.append(f'    scale {self._scale.value():.2f}'.rstrip('0').rstrip('.') + "")
        # Simplifie 1.00 → 1
        lines[-1] = re.sub(r'scale (\d+)\.0+$', r'scale \1', lines[-1])

        lines.append(f'    position x={self._pos_x.value()} y={self._pos_y.value()}')

        tr = self._transform.currentText()
        if tr != "normal":
            lines.append(f'    transform "{tr}"')

        if self._vrr is not None:
            vrr_idx = self._vrr.currentIndex()
            if vrr_idx == 1:
                lines.append("    variable-refresh-rate")
            elif vrr_idx == 2:
                lines.append('    variable-refresh-rate on-demand')

        lines.append("}")
        return "\n".join(lines)


class DisplayTab(BaseTab):

    def _build_ui(self):
        help_lbl = QLabel(
            "<b>Configuration des moniteurs</b><br>"
            "Les moniteurs détectés par Niri sont listés ci-dessous.<br>"
            "Vous pouvez configurer la résolution, l'échelle, la position et la rotation de chaque écran.<br>"
            "Un moniteur désactivé (case décochée) est ignoré par Niri — il utilise ses valeurs par défaut."
        )
        help_lbl.setWordWrap(True)
        help_lbl.setTextFormat(Qt.TextFormat.RichText)
        self._layout.addWidget(help_lbl)

        self._cards: dict[str, OutputCard] = {}
        self._cards_container = QVBoxLayout()
        container_w = QWidget()
        container_w.setLayout(self._cards_container)
        self._layout.addWidget(container_w)

        # Bouton pour ajouter un moniteur non détecté
        btn_add = QPushButton("+ Ajouter un moniteur manuellement")
        btn_add.setToolTip("Ajoute une configuration pour un moniteur dont le nom est connu mais non branché.")
        btn_add.clicked.connect(self._add_manual)
        self._layout.addWidget(btn_add)

        # Charger les moniteurs détectés par Niri et pré-remplir avec leurs valeurs live
        self._live_outputs = self.config_manager.get_niri_outputs()
        for out in self._live_outputs:
            card = self._add_card(
                connector=out["connector"],
                description=out["description"],
                modes=out["modes"],
                vrr_supported=out["vrr_supported"],
            )
            self._prefill_from_live(card, out)

    def _prefill_from_live(self, card: OutputCard, out: dict) -> None:
        """Pré-remplit une carte avec les valeurs live de `niri msg outputs`."""
        mode = out.get("current_mode", "")
        if mode:
            idx = card._mode.findText(mode)
            if idx >= 0:
                card._mode.setCurrentIndex(idx)
            else:
                card._mode.setCurrentText(mode)

        card._scale.setValue(float(out.get("scale", 1.0)))

        pos = out.get("position", {})
        card._pos_x.setValue(int(pos.get("x", 0)))
        card._pos_y.setValue(int(pos.get("y", 0)))

        tr = out.get("transform", "normal")
        idx = card._transform.findText(tr)
        if idx >= 0:
            card._transform.setCurrentIndex(idx)

        # Moniteur actif → case cochée par défaut
        card._enabled.setChecked(True)

    def _add_card(self, connector: str, description: str = "",
                  modes: list = None, vrr_supported: bool = False) -> OutputCard:
        card = OutputCard(connector, description, modes or [], vrr_supported)
        self._cards[connector] = card
        self._cards_container.addWidget(card)
        return card

    def _add_manual(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Ajouter un moniteur")
        layout = QVBoxLayout(dlg)
        form = QFormLayout()
        conn_edit = QLineEdit()
        conn_edit.setPlaceholderText("ex: DP-1  ou  HDMI-A-1")
        conn_edit.setToolTip("Nom du connecteur tel qu'affiché par 'niri msg outputs'")
        form.addRow("Connecteur :", conn_edit)
        layout.addLayout(form)
        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(dlg.accept)
        btns.rejected.connect(dlg.reject)
        layout.addWidget(btns)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            conn = conn_edit.text().strip()
            if conn and conn not in self._cards:
                self._add_card(conn, description="(ajouté manuellement)")

    # ── données ───────────────────────────────────────────────────────────────

    def load(self, nodes):
        for node in nodes:
            if node.name != "output":
                continue
            connector = node.first_arg("")
            if not connector:
                continue
            if connector not in self._cards:
                # Moniteur dans le fichier mais non détecté — créer la carte
                self._add_card(connector, description="(non détecté)")
            self._cards[connector].load_from_node(node)

    def to_kdl(self) -> str:
        parts = []
        for connector, card in self._cards.items():
            parts.append(card.to_kdl())
        return "\n\n".join(parts) + ("\n" if parts else "")
