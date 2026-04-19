"""
Onglet Divers — paramètres miscellaneous de Niri.
"""

from PyQt6.QtWidgets import (
    QGroupBox, QFormLayout, QVBoxLayout, QHBoxLayout, QWidget,
    QCheckBox, QSpinBox, QComboBox, QLabel, QLineEdit,
    QListWidget, QListWidgetItem, QPushButton,
    QDialog, QDialogButtonBox,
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


class _EnvDialog(QDialog):
    def __init__(self, key: str = "", val: str = "", parent=None):
        super().__init__(parent)
        self.setWindowTitle("Variable d'environnement")
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self._key = QLineEdit(key)
        self._key.setPlaceholderText("NOM_VARIABLE")
        form.addRow("Nom :", self._key)
        self._val = QLineEdit(val)
        self._val.setPlaceholderText("valeur")
        form.addRow("Valeur :", self._val)
        layout.addLayout(form)
        btns = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        layout.addWidget(btns)

    def result_data(self) -> tuple[str, str]:
        return self._key.text().strip(), self._val.text().strip()


class MiscTab(BaseTab):

    def _build_ui(self):
        # ── Fenêtres ──────────────────────────────────────────────────────────
        win_grp, win_form = _grp("Fenêtres")

        self._no_csd = QCheckBox("Préférer les décorations côté serveur (prefer-no-csd)")
        self._no_csd.setToolTip(
            "prefer-no-csd : demande aux applications GTK/Qt d'utiliser les\n"
            "décorations gérées par Niri plutôt que par l'application elle-même.\n"
            "Recommandé pour un rendu plus cohérent."
        )
        win_form.addRow(self._no_csd)

        self._layout.addWidget(win_grp)

        # ── Captures d'écran ──────────────────────────────────────────────────
        scr_grp, scr_form = _grp("Captures d'écran")

        self._scr_path = QComboBox()
        self._scr_path.setEditable(True)
        self._scr_path.addItems([
            "null  (désactivé)",
            "~/Pictures/Screenshots/%Y-%m-%dT%H:%M:%S.png",
            "~/Desktop/%Y-%m-%dT%H:%M:%S.png",
            "~/Images/Captures/%Y-%m-%dT%H:%M:%S.png",
        ])
        self._scr_path.setToolTip(
            "Chemin de sauvegarde des captures d'écran.\n"
            "null = les captures ne sont pas enregistrées automatiquement\n"
            "(utiles si vous utilisez un outil comme slurp/grimblast).\n\n"
            "Variables disponibles : %Y %m %d %H %M %S\n"
            "Exemple : ~/Images/%Y-%m-%d_%H-%M-%S.png"
        )
        scr_form.addRow(_lbl("Chemin de sauvegarde"), self._scr_path)

        self._layout.addWidget(scr_grp)

        # ── Curseur ───────────────────────────────────────────────────────────
        cur_grp, cur_form = _grp("Curseur")

        self._cursor_theme = QLineEdit()
        self._cursor_theme.setPlaceholderText("ex: capitaine-cursors, Adwaita, Breeze")
        self._cursor_theme.setToolTip(
            "Thème de curseur XCursor.\n"
            "Les thèmes installés se trouvent dans /usr/share/icons/ ou ~/.local/share/icons/"
        )
        cur_form.addRow(_lbl("Thème (xcursor-theme)"), self._cursor_theme)

        self._cursor_size = QSpinBox()
        self._cursor_size.setRange(8, 256)
        self._cursor_size.setSuffix(" px")
        self._cursor_size.setValue(24)
        self._cursor_size.setToolTip(
            "Taille du curseur en pixels.\n"
            "Valeurs courantes : 16, 24 (défaut), 32, 48."
        )
        cur_form.addRow(_lbl("Taille (xcursor-size)"), self._cursor_size)

        self._layout.addWidget(cur_grp)

        # ── Variables d'environnement ─────────────────────────────────────────
        env_grp = QGroupBox("Variables d'environnement")
        env_grp.setToolTip(
            "Variables exportées dans l'environnement de Niri et de tous les processus enfants.\n"
            "Utile pour forcer Wayland pour Qt, Electron, etc."
        )
        env_vbox = QVBoxLayout(env_grp)

        self._env_list = QListWidget()
        self._env_list.setAlternatingRowColors(True)
        self._env_list.itemDoubleClicked.connect(self._edit_env)
        env_vbox.addWidget(self._env_list)

        env_btns = QHBoxLayout()
        btn_add_env = QPushButton("+ Ajouter")
        btn_add_env.clicked.connect(self._add_env)
        env_btns.addWidget(btn_add_env)
        btn_edit_env = QPushButton("✏ Modifier")
        btn_edit_env.clicked.connect(self._edit_env)
        env_btns.addWidget(btn_edit_env)
        btn_del_env = QPushButton("✕ Supprimer")
        btn_del_env.clicked.connect(self._del_env)
        env_btns.addWidget(btn_del_env)
        env_btns.addStretch()
        env_vbox.addLayout(env_btns)

        self._layout.addWidget(env_grp)

        # ── Overlay des raccourcis ─────────────────────────────────────────────
        hk_grp, hk_form = _grp("Overlay des raccourcis")

        self._hk_skip = QCheckBox("Ne pas afficher au démarrage")
        self._hk_skip.setToolTip(
            "skip-at-startup : désactive l'affichage automatique de l'overlay\n"
            "des raccourcis lors du premier démarrage de Niri."
        )
        hk_form.addRow(self._hk_skip)

        self._layout.addWidget(hk_grp)

        # ── Debug ─────────────────────────────────────────────────────────────
        dbg_grp, dbg_form = _grp("Debug")

        self._dbg_xdg_activation = QCheckBox("honor-xdg-activation-with-invalid-serial")
        self._dbg_xdg_activation.setToolTip(
            "Accepte les demandes d'activation de fenêtre XDG même avec un\n"
            "serial invalide.\n"
            "Nécessaire pour certains shells comme Noctalia/Quickshell."
        )
        dbg_form.addRow(self._dbg_xdg_activation)

        self._dbg_render_drm_device = QLineEdit()
        self._dbg_render_drm_device.setPlaceholderText("(vide = automatique)  ex: /dev/dri/renderD128")
        self._dbg_render_drm_device.setToolTip(
            "render-drm-device : force l'utilisation d'un périphérique DRM spécifique pour le rendu.\n"
            "Utile sur les systèmes multi-GPU."
        )
        dbg_form.addRow(_lbl("Périphérique de rendu"), self._dbg_render_drm_device)

        self._layout.addWidget(dbg_grp)

    # ── environnement ─────────────────────────────────────────────────────────

    def _add_env(self):
        dlg = _EnvDialog(parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            k, v = dlg.result_data()
            if k:
                item = QListWidgetItem(f"{k} = {v}")
                item.setData(Qt.ItemDataRole.UserRole, (k, v))
                self._env_list.addItem(item)

    def _edit_env(self, *_):
        row = self._env_list.currentRow()
        if row < 0:
            return
        item = self._env_list.item(row)
        k, v = item.data(Qt.ItemDataRole.UserRole)
        dlg = _EnvDialog(k, v, parent=self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            k, v = dlg.result_data()
            if k:
                item.setText(f"{k} = {v}")
                item.setData(Qt.ItemDataRole.UserRole, (k, v))

    def _del_env(self):
        row = self._env_list.currentRow()
        if row >= 0:
            self._env_list.takeItem(row)

    # ── données ───────────────────────────────────────────────────────────────

    def load(self, nodes):
        self._no_csd.setChecked(self._find(nodes, "prefer-no-csd") is not None)

        sp = self._find(nodes, "screenshot-path")
        if sp:
            val = sp.first_arg(None)
            if val is None:
                self._scr_path.setCurrentText("null  (désactivé)")
            else:
                self._scr_path.setCurrentText(str(val))

        cursor = self._find(nodes, "cursor")
        if cursor:
            ct = cursor.child("xcursor-theme")
            if ct:
                self._cursor_theme.setText(str(ct.first_arg("")))
            cs = cursor.child("xcursor-size")
            if cs:
                self._cursor_size.setValue(int(cs.first_arg(24)))

        env = self._find(nodes, "environment")
        if env and env.children:
            self._env_list.clear()
            for c in env.children:
                val = str(c.first_arg(""))
                item = QListWidgetItem(f"{c.name} = {val}")
                item.setData(Qt.ItemDataRole.UserRole, (c.name, val))
                self._env_list.addItem(item)

        hk = self._find(nodes, "hotkey-overlay")
        if hk:
            self._hk_skip.setChecked(hk.has_child("skip-at-startup"))

        dbg = self._find(nodes, "debug")
        if dbg:
            self._dbg_xdg_activation.setChecked(
                dbg.has_child("honor-xdg-activation-with-invalid-serial")
            )
            rdd = dbg.child("render-drm-device")
            if rdd:
                self._dbg_render_drm_device.setText(str(rdd.first_arg("")))

    def to_kdl(self) -> str:
        lines = []

        if self._no_csd.isChecked():
            lines.append("prefer-no-csd")

        scr_val = self._scr_path.currentText().strip()
        if scr_val.startswith("null"):
            lines.append("screenshot-path null")
        elif scr_val:
            lines.append(f'screenshot-path "{scr_val}"')

        lines.append("")

        # Environment
        if self._env_list.count() > 0:
            lines.append("environment {")
            for i in range(self._env_list.count()):
                k, v = self._env_list.item(i).data(Qt.ItemDataRole.UserRole)
                lines.append(f'    {k} "{v}"')
            lines.append("}")
            lines.append("")

        # Cursor
        theme = self._cursor_theme.text().strip()
        if theme or self._cursor_size.value() != 24:
            lines.append("cursor {")
            if theme:
                lines.append(f'    xcursor-theme "{theme}"')
            lines.append(f"    xcursor-size {self._cursor_size.value()}")
            lines.append("}")
            lines.append("")

        # Hotkey overlay
        if self._hk_skip.isChecked():
            lines.append("hotkey-overlay {")
            lines.append("    skip-at-startup")
            lines.append("}")
            lines.append("")

        # Debug
        dbg_lines = []
        if self._dbg_xdg_activation.isChecked():
            dbg_lines.append("    honor-xdg-activation-with-invalid-serial")
        rdd = self._dbg_render_drm_device.text().strip()
        if rdd:
            dbg_lines.append(f'    render-drm-device "{rdd}"')
        if dbg_lines:
            lines.append("debug {")
            lines.extend(dbg_lines)
            lines.append("}")

        return "\n".join(lines) + "\n"
