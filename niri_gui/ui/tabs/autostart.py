"""
Onglet Démarrage automatique — gère les applications lancées au démarrage de Niri.
"""

from PyQt6.QtWidgets import (
    QGroupBox, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QDialog, QFormLayout, QLineEdit, QComboBox,
    QDialogButtonBox, QLabel, QWidget,
)
from PyQt6.QtCore import Qt

from niri_gui.ui.tabs.base import BaseTab


_HELP_TEXT = (
    "<b>spawn-at-startup</b> / <b>spawn-sh-at-startup</b><br><br>"
    "Commandes lancées automatiquement au démarrage de Niri.<br><br>"
    "<b>spawn</b> : lance un exécutable directement (sans shell).<br>"
    "<b>spawn-sh</b> : passe par <code>sh -c</code> — permet les pipes, "
    "redirections et variables d'environnement.<br><br>"
    "Exemple : <code>spawn-sh \"waybar &amp; dunst\"</code>"
)


class _EntryDialog(QDialog):
    def __init__(self, cmd: str = "", kind: str = "spawn-sh", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Commande de démarrage")
        self.setMinimumWidth(500)
        layout = QVBoxLayout(self)

        form = QFormLayout()
        self._kind = QComboBox()
        self._kind.addItems(["spawn-sh (via shell)", "spawn (direct)"])
        self._kind.setCurrentIndex(0 if kind == "spawn-sh" else 1)
        self._kind.setToolTip(
            "spawn-sh : passe par 'sh -c', utile pour les pipelines.\n"
            "spawn : exécutable direct, plus fiable pour un seul programme."
        )
        form.addRow("Type :", self._kind)

        self._cmd = QLineEdit(cmd)
        self._cmd.setPlaceholderText("ex: waybar  ou  qs -c mon-shell")
        self._cmd.setToolTip("Commande ou script à lancer au démarrage.")
        form.addRow("Commande :", self._cmd)
        layout.addLayout(form)

        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def result_data(self) -> tuple[str, str]:
        kind = "spawn-sh" if self._kind.currentIndex() == 0 else "spawn"
        return kind, self._cmd.text().strip()


class AutostartTab(BaseTab):

    def _build_ui(self):
        # Aide
        help_lbl = QLabel(_HELP_TEXT)
        help_lbl.setWordWrap(True)
        help_lbl.setTextFormat(Qt.TextFormat.RichText)
        self._layout.addWidget(help_lbl)

        grp = QGroupBox("Applications lancées au démarrage")
        vbox = QVBoxLayout(grp)

        self._list = QListWidget()
        self._list.setAlternatingRowColors(True)
        self._list.setToolTip("Double-cliquez sur une entrée pour la modifier.")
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

        btn_del = QPushButton("✕ Supprimer")
        btn_del.clicked.connect(self._delete_selected)
        btn_row.addWidget(btn_del)

        btn_row.addStretch()

        btn_up = QPushButton("↑")
        btn_up.setToolTip("Déplacer vers le haut")
        btn_up.clicked.connect(self._move_up)
        btn_row.addWidget(btn_up)

        btn_down = QPushButton("↓")
        btn_down.setToolTip("Déplacer vers le bas")
        btn_down.clicked.connect(self._move_down)
        btn_row.addWidget(btn_down)

        vbox.addLayout(btn_row)
        self._layout.addWidget(grp)

    # ── données ───────────────────────────────────────────────────────────────

    def load(self, nodes):
        self._list.clear()
        for node in nodes:
            if node.name in ("spawn-sh-at-startup", "spawn-at-startup"):
                cmd = node.first_arg("")
                kind = "spawn-sh" if "sh" in node.name else "spawn"
                item = QListWidgetItem(f"[{kind}]  {cmd}")
                item.setData(Qt.ItemDataRole.UserRole, (kind, cmd))
                self._list.addItem(item)

    def to_kdl(self) -> str:
        lines = []
        for i in range(self._list.count()):
            kind, cmd = self._list.item(i).data(Qt.ItemDataRole.UserRole)
            kdl_name = "spawn-sh-at-startup" if kind == "spawn-sh" else "spawn-at-startup"
            # Échappe les guillemets dans la commande
            safe = cmd.replace('\\', '\\\\').replace('"', '\\"')
            lines.append(f'{kdl_name} "{safe}"')
        return "\n".join(lines) + ("\n" if lines else "")

    # ── actions ───────────────────────────────────────────────────────────────

    def _add(self):
        dlg = _EntryDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            kind, cmd = dlg.result_data()
            if cmd:
                item = QListWidgetItem(f"[{kind}]  {cmd}")
                item.setData(Qt.ItemDataRole.UserRole, (kind, cmd))
                self._list.addItem(item)

    def _edit_selected(self, *_):
        row = self._list.currentRow()
        if row < 0:
            return
        item = self._list.item(row)
        kind, cmd = item.data(Qt.ItemDataRole.UserRole)
        dlg = _EntryDialog(cmd, kind, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            kind, cmd = dlg.result_data()
            if cmd:
                item.setText(f"[{kind}]  {cmd}")
                item.setData(Qt.ItemDataRole.UserRole, (kind, cmd))

    def _delete_selected(self):
        row = self._list.currentRow()
        if row >= 0:
            self._list.takeItem(row)

    def _move_up(self):
        row = self._list.currentRow()
        if row > 0:
            item = self._list.takeItem(row)
            self._list.insertItem(row - 1, item)
            self._list.setCurrentRow(row - 1)

    def _move_down(self):
        row = self._list.currentRow()
        if row < self._list.count() - 1:
            item = self._list.takeItem(row)
            self._list.insertItem(row + 1, item)
            self._list.setCurrentRow(row + 1)
