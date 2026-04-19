"""
Classe de base pour tous les onglets de configuration.
"""

from typing import List
from PyQt6.QtWidgets import QScrollArea, QWidget, QVBoxLayout, QLabel, QFrame
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

from niri_gui.kdl.parser import KDLNode


def make_section_title(text: str) -> QLabel:
    """Titre de section en gras, couleur accent."""
    lbl = QLabel(text)
    lbl.setObjectName("section_title")
    font = lbl.font()
    font.setBold(True)
    font.setPointSize(font.pointSize() + 1)
    lbl.setFont(font)
    return lbl


def make_separator() -> QFrame:
    """Ligne de séparation horizontale fine."""
    sep = QFrame()
    sep.setFrameShape(QFrame.Shape.HLine)
    sep.setFrameShadow(QFrame.Shadow.Plain)
    sep.setFixedHeight(1)
    return sep


class BaseTab(QScrollArea):
    """
    Chaque onglet est une QScrollArea contenant un widget central
    avec un layout vertical. Les sous-classes implémentent :
      - _build_ui()  : construit les widgets
      - load(nodes)  : charge les valeurs depuis l'AST KDL
      - to_kdl()     : génère le texte KDL depuis l'état de l'UI
    """

    def __init__(self, filename: str, config_manager, parent=None):
        super().__init__(parent)
        self.filename = filename
        self.config_manager = config_manager

        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        self._central = QWidget()
        self._layout = QVBoxLayout(self._central)
        self._layout.setContentsMargins(20, 20, 20, 20)
        self._layout.setSpacing(14)
        self.setWidget(self._central)

        self._build_ui()
        self._layout.addStretch()

    # ── à surcharger ─────────────────────────────────────────────────────────

    def _build_ui(self) -> None:
        raise NotImplementedError

    def load(self, nodes: List[KDLNode]) -> None:
        raise NotImplementedError

    def to_kdl(self) -> str:
        raise NotImplementedError

    # ── utilitaires ──────────────────────────────────────────────────────────

    def _add_section(self, title: str):
        """Ajoute un titre de section + séparateur au layout de l'onglet."""
        if self._layout.count() > 0:
            self._layout.addWidget(make_separator())
        self._layout.addWidget(make_section_title(title))

    def _find(self, nodes: List[KDLNode], name: str) -> KDLNode | None:
        for n in nodes:
            if n.name == name:
                return n
        return None

    def _find_all(self, nodes: List[KDLNode], name: str) -> List[KDLNode]:
        return [n for n in nodes if n.name == name]
