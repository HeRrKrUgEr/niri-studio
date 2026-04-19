"""
Feuille de style globale pour Niri Studio.
Palette inspirée de Catppuccin Mocha (tons neutres, accents bleus/mauves).
"""

# Couleurs de la palette
_C = {
    "base":      "#1e1e2e",
    "mantle":    "#181825",
    "crust":     "#11111b",
    "surface0":  "#313244",
    "surface1":  "#45475a",
    "surface2":  "#585b70",
    "overlay0":  "#6c7086",
    "overlay1":  "#7f849c",
    "text":      "#cdd6f4",
    "subtext":   "#a6adc8",
    "blue":      "#89b4fa",
    "lavender":  "#b4befe",
    "mauve":     "#cba6f7",
    "green":     "#a6e3a1",
    "red":       "#f38ba8",
    "yellow":    "#f9e2af",
    "peach":     "#fab387",
}

STYLESHEET = f"""
/* ── Fenêtre & fond général ──────────────────────────────────────── */
QMainWindow, QWidget {{
    background-color: {_C['base']};
    color: {_C['text']};
    font-family: "Inter", "Noto Sans", "Segoe UI", sans-serif;
    font-size: 13px;
}}

QScrollArea {{
    background-color: {_C['base']};
    border: none;
}}

QScrollArea > QWidget > QWidget {{
    background-color: {_C['base']};
}}

/* ── Onglets ─────────────────────────────────────────────────────── */
QTabWidget::pane {{
    border: none;
    background: {_C['base']};
}}

QTabBar {{
    background: {_C['mantle']};
}}

QTabBar::tab {{
    background: {_C['mantle']};
    color: {_C['subtext']};
    padding: 8px 18px;
    margin-right: 2px;
    border-bottom: 2px solid transparent;
    font-weight: 500;
}}

QTabBar::tab:hover {{
    color: {_C['text']};
    background: {_C['surface0']};
    border-bottom: 2px solid {_C['surface1']};
}}

QTabBar::tab:selected {{
    background: {_C['base']};
    color: {_C['blue']};
    border-bottom: 2px solid {_C['blue']};
    font-weight: 600;
}}

/* ── GroupBox ────────────────────────────────────────────────────── */
QGroupBox {{
    background-color: {_C['mantle']};
    border: 1px solid {_C['surface0']};
    border-radius: 8px;
    margin-top: 18px;
    padding: 8px 10px 10px 10px;
    font-weight: 700;
    font-size: 13px;
    color: {_C['lavender']};
}}

QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    left: 12px;
    top: 2px;
    color: {_C['lavender']};
    font-weight: 700;
    font-size: 13px;
    padding: 0 6px;
    background: {_C['mantle']};
}}

/* ── Champs de saisie ────────────────────────────────────────────── */
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {{
    background: {_C['surface0']};
    color: {_C['text']};
    border: 1px solid {_C['surface1']};
    border-radius: 5px;
    padding: 4px 8px;
    selection-background-color: {_C['blue']};
    selection-color: {_C['base']};
    min-height: 24px;
}}

QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{
    border: 1px solid {_C['blue']};
    background: {_C['surface1']};
}}

QComboBox::drop-down {{
    border: none;
    width: 22px;
}}

QComboBox::down-arrow {{
    image: none;
    width: 0;
    height: 0;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 5px solid {_C['subtext']};
    margin-right: 6px;
}}

QComboBox QAbstractItemView {{
    background: {_C['surface0']};
    color: {_C['text']};
    border: 1px solid {_C['surface1']};
    border-radius: 5px;
    selection-background-color: {_C['blue']};
    selection-color: {_C['base']};
    outline: none;
}}

QSpinBox::up-button, QSpinBox::down-button,
QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{
    background: {_C['surface1']};
    border: none;
    width: 18px;
    border-radius: 3px;
}}

QSpinBox::up-button:hover, QSpinBox::down-button:hover,
QDoubleSpinBox::up-button:hover, QDoubleSpinBox::down-button:hover {{
    background: {_C['overlay0']};
}}

/* ── CheckBox ────────────────────────────────────────────────────── */
QCheckBox {{
    color: {_C['text']};
    spacing: 8px;
}}

QCheckBox::indicator {{
    width: 16px;
    height: 16px;
    border: 2px solid {_C['surface1']};
    border-radius: 4px;
    background: {_C['surface0']};
}}

QCheckBox::indicator:checked {{
    background: {_C['blue']};
    border-color: {_C['blue']};
}}

QCheckBox::indicator:hover {{
    border-color: {_C['blue']};
}}

/* ── RadioButton ─────────────────────────────────────────────────── */
QRadioButton {{
    color: {_C['text']};
    spacing: 8px;
}}

QRadioButton::indicator {{
    width: 16px;
    height: 16px;
    border: 2px solid {_C['surface1']};
    border-radius: 8px;
    background: {_C['surface0']};
}}

QRadioButton::indicator:checked {{
    background: {_C['blue']};
    border-color: {_C['blue']};
}}

/* ── Boutons ─────────────────────────────────────────────────────── */
QPushButton {{
    background: {_C['surface0']};
    color: {_C['text']};
    border: 1px solid {_C['surface1']};
    border-radius: 6px;
    padding: 5px 14px;
    font-weight: 500;
    min-height: 26px;
}}

QPushButton:hover {{
    background: {_C['surface1']};
    border-color: {_C['overlay0']};
    color: {_C['text']};
}}

QPushButton:pressed {{
    background: {_C['surface2']};
}}

/* Bouton "Appliquer" mis en valeur */
QPushButton#btn_apply {{
    background: {_C['blue']};
    color: {_C['base']};
    border: none;
    font-weight: 700;
}}

QPushButton#btn_apply:hover {{
    background: {_C['lavender']};
    color: {_C['base']};
}}

QPushButton#btn_apply:pressed {{
    background: {_C['mauve']};
}}

/* Bouton destructif */
QPushButton#btn_danger {{
    background: transparent;
    color: {_C['red']};
    border: 1px solid {_C['red']};
}}

QPushButton#btn_danger:hover {{
    background: {_C['red']};
    color: {_C['base']};
}}

/* ── ListWidget ──────────────────────────────────────────────────── */
QListWidget {{
    background: {_C['surface0']};
    color: {_C['text']};
    border: 1px solid {_C['surface1']};
    border-radius: 6px;
    outline: none;
}}

QListWidget::item {{
    padding: 4px 8px;
    border-radius: 4px;
}}

QListWidget::item:selected {{
    background: {_C['blue']};
    color: {_C['base']};
}}

QListWidget::item:hover:!selected {{
    background: {_C['surface1']};
}}

/* ── ScrollBar ───────────────────────────────────────────────────── */
QScrollBar:vertical {{
    background: {_C['mantle']};
    width: 8px;
    border-radius: 4px;
    margin: 0;
}}

QScrollBar::handle:vertical {{
    background: {_C['surface1']};
    border-radius: 4px;
    min-height: 24px;
}}

QScrollBar::handle:vertical:hover {{
    background: {_C['overlay0']};
}}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0;
}}

QScrollBar:horizontal {{
    background: {_C['mantle']};
    height: 8px;
    border-radius: 4px;
}}

QScrollBar::handle:horizontal {{
    background: {_C['surface1']};
    border-radius: 4px;
    min-width: 24px;
}}

QScrollBar::handle:horizontal:hover {{
    background: {_C['overlay0']};
}}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
    width: 0;
}}

/* ── Barre d'état ────────────────────────────────────────────────── */
QFrame#toolbar {{
    background: {_C['mantle']};
    border-top: 1px solid {_C['surface0']};
}}

/* ── Label de statut ─────────────────────────────────────────────── */
QLabel#status_ok {{
    color: {_C['green']};
    font-weight: 600;
}}

QLabel#status_err {{
    color: {_C['red']};
    font-weight: 600;
}}

/* ── Séparateur ──────────────────────────────────────────────────── */
QFrame[frameShape="4"],
QFrame[frameShape="HLine"] {{
    color: {_C['surface0']};
    background: {_C['surface0']};
    border: none;
    max-height: 1px;
    margin: 4px 0;
}}

/* ── Label titre de section ──────────────────────────────────────── */
QLabel#section_title {{
    color: {_C['blue']};
    font-size: 14px;
    font-weight: 700;
}}

/* ── Tooltip ─────────────────────────────────────────────────────── */
QToolTip {{
    background: {_C['surface0']};
    color: {_C['text']};
    border: 1px solid {_C['surface1']};
    border-radius: 4px;
    padding: 4px 8px;
}}

/* ── TextEdit (glossaire) ────────────────────────────────────────── */
QTextEdit, QPlainTextEdit {{
    background: {_C['mantle']};
    color: {_C['text']};
    border: 1px solid {_C['surface0']};
    border-radius: 6px;
    selection-background-color: {_C['blue']};
    selection-color: {_C['base']};
}}

/* ── Dialog ──────────────────────────────────────────────────────── */
QDialog {{
    background: {_C['base']};
    color: {_C['text']};
}}

QDialogButtonBox QPushButton {{
    min-width: 80px;
}}
"""

# Couleurs exportées pour usage direct dans le code
COLOR_OK    = _C['green']
COLOR_ERROR = _C['red']
COLOR_BLUE  = _C['blue']
COLOR_MAUVE = _C['mauve']
