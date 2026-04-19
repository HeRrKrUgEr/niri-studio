"""
Fenêtre principale de Niri Studio.
"""

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QPushButton, QLabel, QFrame,
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon, QFont
from niri_gui.ui.style import COLOR_OK, COLOR_ERROR

from niri_gui.config.manager import ConfigManager
from niri_gui.kdl.parser import parse_kdl, KDLNode

from niri_gui.ui.tabs.animation import AnimationTab
from niri_gui.ui.tabs.autostart import AutostartTab
from niri_gui.ui.tabs.display import DisplayTab
from niri_gui.ui.tabs.input_tab import InputTab
from niri_gui.ui.tabs.keybinds import KeybindsTab
from niri_gui.ui.tabs.layout import LayoutTab
from niri_gui.ui.tabs.misc import MiscTab
from niri_gui.ui.tabs.rules import RulesTab
from niri_gui.ui.tabs.glossary import GlossaryTab


_TABS = [
    ("animation.kdl",  "Animations",     AnimationTab),
    ("autostart.kdl",  "Démarrage",      AutostartTab),
    ("display.kdl",    "Affichage",      DisplayTab),
    ("input.kdl",      "Entrée",         InputTab),
    ("keybinds.kdl",   "Raccourcis",     KeybindsTab),
    ("layout.kdl",     "Disposition",    LayoutTab),
    ("misc.kdl",       "Divers",         MiscTab),
    ("rules.kdl",      "Règles",         RulesTab),
]


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Niri Config GUI")
        self.resize(1100, 780)
        self.config_manager = ConfigManager()
        self._tab_map: dict[str, object] = {}
        self._setup_ui()
        self._load_all()

    # ── construction UI ───────────────────────────────────────────────────────

    def _setup_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        vbox = QVBoxLayout(root)
        vbox.setContentsMargins(0, 0, 0, 0)
        vbox.setSpacing(0)

        # Onglets
        self.tab_widget = QTabWidget()
        self.tab_widget.setDocumentMode(True)
        vbox.addWidget(self.tab_widget)

        _ICONS = {
            "Animations": "⚡",
            "Démarrage":  "🚀",
            "Affichage":  "🖥",
            "Entrée":     "⌨",
            "Raccourcis": "🔑",
            "Disposition":"▦",
            "Divers":     "⚙",
            "Règles":     "📋",
        }

        for filename, label, TabClass in _TABS:
            tab = TabClass(filename, self.config_manager)
            self._tab_map[filename] = tab
            display = f"  {_ICONS.get(label, '')} {label}  "
            self.tab_widget.addTab(tab, display)

        self._glossary_tab = GlossaryTab()
        self.tab_widget.addTab(self._glossary_tab, "  📖 Glossaire  ")

        # Barre d'outils inférieure
        bar = QFrame()
        bar.setObjectName("toolbar")
        bar_layout = QHBoxLayout(bar)
        bar_layout.setContentsMargins(16, 8, 16, 8)
        bar_layout.setSpacing(8)

        self._status = QLabel("")
        self._status.setObjectName("status_ok")
        bar_layout.addWidget(self._status)
        bar_layout.addStretch()

        btn_save = QPushButton("💾  Sauvegarder l'onglet")
        btn_save.setToolTip("Sauvegarde uniquement l'onglet actif (crée un .bak automatiquement)")
        btn_save.clicked.connect(self._save_current)
        bar_layout.addWidget(btn_save)

        btn_save_all = QPushButton("💾  Tout sauvegarder")
        btn_save_all.setToolTip("Sauvegarde tous les onglets modifiés")
        btn_save_all.clicked.connect(self._save_all)
        bar_layout.addWidget(btn_save_all)

        btn_apply = QPushButton("✓  Appliquer & Recharger Niri")
        btn_apply.setObjectName("btn_apply")
        btn_apply.setToolTip("Sauvegarde tout puis recharge la config Niri via 'niri msg action reload-config'")
        btn_apply.setDefault(True)
        btn_apply.clicked.connect(self._save_and_reload)
        bar_layout.addWidget(btn_apply)

        vbox.addWidget(bar)

    # ── chargement ────────────────────────────────────────────────────────────

    def _load_all(self):
        # Nœuds supplémentaires (basicsettings.kdl) — chargés APRÈS les cfg/,
        # leurs valeurs priment sur les cfg/ pour les mêmes blocs.
        supp_nodes = self.config_manager.get_supplementary_nodes()
        # Seuls les blocs uniques de basicsettings sont fusionnés dans les onglets cfg.
        # Les blocs accumulatifs (window-rule, spawn-*, output…) sont gérés par Niri
        # directement via basicsettings.kdl — les inclure ici les ferait doubler à chaque save.
        supp_single = [n for n in supp_nodes if n.name in _SINGLE_BLOCKS]

        for filename, tab in self._tab_map.items():
            try:
                content = self.config_manager.read_file(filename)
                cfg_nodes = parse_kdl(content)
                merged = _merge_node_lists(cfg_nodes, supp_single)
                tab.load(merged)
            except Exception as exc:
                self._set_status(f"⚠ Erreur chargement {filename} : {exc}", error=True)

    # ── sauvegarde ────────────────────────────────────────────────────────────

    def _save_current(self):
        current = self.tab_widget.currentWidget()
        for filename, tab in self._tab_map.items():
            if tab is current:
                self._save_tab(filename, tab)
                return

    def _save_all(self):
        errors = []
        for filename, tab in self._tab_map.items():
            ok, msg = self._save_tab(filename, tab, silent=True)
            if not ok:
                errors.append(msg)
        if errors:
            self._set_status("⚠ Erreurs : " + " | ".join(errors), error=True)
        else:
            self._set_status("✓ Tous les fichiers sauvegardés.")

    def _save_tab(self, filename: str, tab, silent: bool = False):
        try:
            content = tab.to_kdl()
            self.config_manager.write_file(filename, content)
            if not silent:
                self._set_status(f"✓ {filename} sauvegardé.")
            return True, ""
        except Exception as exc:
            msg = f"{filename} : {exc}"
            if not silent:
                self._set_status(f"⚠ Erreur — {msg}", error=True)
            return False, msg

    def _save_and_reload(self):
        self._save_all()
        ok, msg = self.config_manager.reload_niri()
        if ok:
            self._set_status("✓ Config rechargée avec succès.")
        else:
            self._set_status(f"⚠ Rechargement échoué : {msg}", error=True)

    # ── statut ────────────────────────────────────────────────────────────────

    def _set_status(self, text: str, error: bool = False):
        self._status.setText(text)
        self._status.setObjectName("status_err" if error else "status_ok")
        # Forcer le re-rendu du style après changement d'objectName
        self._status.style().unpolish(self._status)
        self._status.style().polish(self._status)
        QTimer.singleShot(8000, lambda: self._status.setText(""))


# ─── Fusion de listes de nœuds KDL ───────────────────────────────────────────
#
# Les blocs uniques (input, layout, animations…) sont fusionnés au niveau
# de leurs enfants — les valeurs de `override` (basicsettings.kdl, chargé
# après les cfg/) priment sur celles de `base` (cfg/*.kdl).
# Les blocs cumulatifs (window-rule, layer-rule, spawn-*) sont simplement
# additionnés.

_SINGLE_BLOCKS = {
    "input", "layout", "animations", "cursor", "environment",
    "debug", "hotkey-overlay", "overview", "gestures",
}


def _merge_node_lists(base: list, override: list) -> list:
    base_single:    dict[str, KDLNode] = {}
    base_multi:     list[KDLNode]      = []
    override_single: dict[str, KDLNode] = {}
    override_multi:  list[KDLNode]      = []

    for n in base:
        (base_single if n.name in _SINGLE_BLOCKS else base_multi).append(n) \
            if n.name not in _SINGLE_BLOCKS else base_single.__setitem__(n.name, n)

    for n in override:
        (override_single if n.name in _SINGLE_BLOCKS else override_multi).append(n) \
            if n.name not in _SINGLE_BLOCKS else override_single.__setitem__(n.name, n)

    result: list[KDLNode] = []

    # Blocs uniques : fusion enfant par enfant, override gagne
    all_single = set(base_single) | set(override_single)
    for name in all_single:
        if name in base_single and name in override_single:
            result.append(_merge_block(base_single[name], override_single[name]))
        elif name in override_single:
            result.append(override_single[name])
        else:
            result.append(base_single[name])

    # Blocs cumulatifs : tous conservés (base d'abord, puis override)
    result.extend(base_multi)
    result.extend(override_multi)

    return result


def _merge_block(base: KDLNode, override: KDLNode) -> KDLNode:
    """Fusionne deux blocs KDL. Pour chaque enfant, override gagne."""
    merged = KDLNode(
        name=base.name,
        args=override.args if override.args else base.args,
        props={**base.props, **override.props},
    )
    # Index des enfants : on prend override si présent, sinon base
    seen: dict[str, KDLNode] = {}
    for c in (base.children or []):
        seen[c.name] = c
    for c in (override.children or []):
        seen[c.name] = c  # override écrase

    # Ordre : enfants override en premier (respecte l'ordre du fichier effectif)
    order: list[str] = []
    for c in (override.children or []):
        if c.name not in order:
            order.append(c.name)
    for c in (base.children or []):
        if c.name not in order:
            order.append(c.name)

    merged.children = [seen[k] for k in order]
    return merged
