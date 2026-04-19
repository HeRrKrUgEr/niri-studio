"""
Onglet Entrée — clavier, pavé tactile, souris, focus.
"""

from PyQt6.QtWidgets import (
    QGroupBox, QFormLayout, QVBoxLayout, QHBoxLayout, QWidget,
    QCheckBox, QComboBox, QDoubleSpinBox, QLabel, QLineEdit,
)
from PyQt6.QtCore import Qt

from niri_gui.ui.tabs.base import BaseTab

_ACCEL_PROFILES = ["(par défaut)", "adaptive", "flat"]
_CLICK_METHODS  = ["(par défaut)", "button-areas", "clickfinger"]
_SCROLL_METHODS = ["(par défaut)", "two-finger", "edge", "on-button-down", "no-scroll"]
_TAP_MAPS       = ["(par défaut)", "left-middle-right", "left-right-middle"]


def _grp(title: str) -> tuple[QGroupBox, QFormLayout]:
    g = QGroupBox(title)
    f = QFormLayout(g)
    return g, f


def _lbl(text: str, tip: str = "") -> QLabel:
    l = QLabel(text)
    if tip:
        l.setToolTip(tip)
    return l


class InputTab(BaseTab):

    def _build_ui(self):
        # ── Clavier ───────────────────────────────────────────────────────────
        kb_grp, kb_form = _grp("Clavier")

        self._kb_layout = QLineEdit()
        self._kb_layout.setPlaceholderText("ex: fr, us, de  (vide = système)")
        self._kb_layout.setToolTip(
            "Disposition du clavier XKB.\nVide = utilise la disposition du système.\n"
            "Exemple : 'fr' pour AZERTY, 'us' pour QWERTY."
        )
        kb_form.addRow(_lbl("Disposition (xkb layout)"), self._kb_layout)

        self._kb_variant = QLineEdit()
        self._kb_variant.setPlaceholderText("ex: nodeadkeys, intl  (optionnel)")
        self._kb_variant.setToolTip(
            "Variante de la disposition XKB.\n"
            "Exemple : 'nodeadkeys' pour le français sans touches mortes."
        )
        kb_form.addRow(_lbl("Variante (xkb variant)"), self._kb_variant)

        self._kb_model = QLineEdit()
        self._kb_model.setPlaceholderText("optionnel")
        self._kb_model.setToolTip("Modèle de clavier XKB (rarement nécessaire).")
        kb_form.addRow(_lbl("Modèle (xkb model)"), self._kb_model)

        self._kb_options = QLineEdit()
        self._kb_options.setPlaceholderText("ex: compose:ralt,caps:escape")
        self._kb_options.setToolTip(
            "Options XKB séparées par des virgules.\n"
            "Exemples :\n"
            "  compose:ralt      — touche Alt droit = Compose\n"
            "  caps:escape       — Caps Lock = Escape\n"
            "  grp:alt_shift_toggle — Alt+Shift change de disposition"
        )
        kb_form.addRow(_lbl("Options (xkb options)"), self._kb_options)

        self._numlock = QCheckBox("Activer NumLock au démarrage")
        self._numlock.setToolTip("Active automatiquement le verrou numérique à la connexion.")
        kb_form.addRow(self._numlock)

        self._repeat_delay = QDoubleSpinBox()
        self._repeat_delay.setRange(0, 5000)
        self._repeat_delay.setDecimals(0)
        self._repeat_delay.setSuffix(" ms")
        self._repeat_delay.setValue(600)
        self._repeat_delay.setSpecialValueText("(par défaut)")
        self._repeat_delay.setToolTip(
            "Délai avant la répétition d'une touche maintenue enfoncée (en ms).\n"
            "Valeur 0 = utilise la valeur par défaut du système."
        )
        kb_form.addRow(_lbl("Délai de répétition"), self._repeat_delay)

        self._repeat_rate = QDoubleSpinBox()
        self._repeat_rate.setRange(0, 200)
        self._repeat_rate.setDecimals(0)
        self._repeat_rate.setSuffix(" car/s")
        self._repeat_rate.setValue(25)
        self._repeat_rate.setSpecialValueText("(par défaut)")
        self._repeat_rate.setToolTip(
            "Vitesse de répétition d'une touche maintenue (caractères par seconde).\n"
            "Valeur 0 = utilise la valeur par défaut du système."
        )
        kb_form.addRow(_lbl("Vitesse de répétition"), self._repeat_rate)

        self._layout.addWidget(kb_grp)

        # ── Pavé tactile ──────────────────────────────────────────────────────
        tp_grp, tp_form = _grp("Pavé tactile (touchpad)")

        self._tp_tap = QCheckBox("Activer le tap-to-click")
        self._tp_tap.setToolTip("Tapotement = clic gauche.")
        tp_form.addRow(self._tp_tap)

        self._tp_tap_map = QComboBox()
        self._tp_tap_map.addItems(_TAP_MAPS)
        self._tp_tap_map.setToolTip(
            "Correspondance des zones de tap avec les boutons de souris.\n"
            "left-middle-right : 1 doigt=gauche, 2=milieu, 3=droit\n"
            "left-right-middle : 1 doigt=gauche, 2=droit, 3=milieu"
        )
        tp_form.addRow(_lbl("Boutons tap"), self._tp_tap_map)

        self._tp_natural = QCheckBox("Défilement naturel (naturel = inversé)")
        self._tp_natural.setToolTip(
            "Le contenu suit le doigt (style macOS).\n"
            "Décoché = défilement classique."
        )
        tp_form.addRow(self._tp_natural)

        self._tp_dwt = QCheckBox("Désactiver pendant la frappe (DWT)")
        self._tp_dwt.setToolTip(
            "Désactive le pavé tactile automatiquement quand vous tapez au clavier.\n"
            "Évite les mouvements accidentels."
        )
        tp_form.addRow(self._tp_dwt)

        self._tp_dwmouse = QCheckBox("Désactiver quand la souris est connectée")
        self._tp_dwmouse.setToolTip("Désactive le pavé tactile quand une souris externe est branchée.")
        tp_form.addRow(self._tp_dwmouse)

        self._tp_middle = QCheckBox("Émulation du bouton du milieu")
        self._tp_middle.setToolTip("Clic simultané gauche+droit = clic bouton du milieu.")
        tp_form.addRow(self._tp_middle)

        self._tp_accel_profile = QComboBox()
        self._tp_accel_profile.addItems(_ACCEL_PROFILES)
        self._tp_accel_profile.setToolTip(
            "Profil d'accélération du pointeur :\n"
            "adaptive (par défaut) : accélération selon la vitesse.\n"
            "flat : vitesse constante, sans accélération."
        )
        tp_form.addRow(_lbl("Profil d'accélération"), self._tp_accel_profile)

        self._tp_accel_speed = QDoubleSpinBox()
        self._tp_accel_speed.setRange(-1.0, 1.0)
        self._tp_accel_speed.setSingleStep(0.1)
        self._tp_accel_speed.setDecimals(2)
        self._tp_accel_speed.setValue(0.0)
        self._tp_accel_speed.setToolTip(
            "Vitesse d'accélération (-1.0 à 1.0).\n"
            "0.0 = vitesse par défaut | -1.0 = très lent | 1.0 = très rapide."
        )
        tp_form.addRow(_lbl("Vitesse (-1.0 à 1.0)"), self._tp_accel_speed)

        self._tp_scroll_method = QComboBox()
        self._tp_scroll_method.addItems(_SCROLL_METHODS)
        self._tp_scroll_method.setToolTip(
            "Méthode de défilement :\n"
            "two-finger : 2 doigts (recommandé)\n"
            "edge : bord du pavé\n"
            "on-button-down : bouton maintenu\n"
            "no-scroll : pas de défilement"
        )
        tp_form.addRow(_lbl("Méthode de défilement"), self._tp_scroll_method)

        self._tp_click_method = QComboBox()
        self._tp_click_method.addItems(_CLICK_METHODS)
        self._tp_click_method.setToolTip(
            "Méthode de clic physique sur le pavé :\n"
            "button-areas : zones gauche/droite/milieu\n"
            "clickfinger : nombre de doigts détermine le bouton"
        )
        tp_form.addRow(_lbl("Méthode de clic"), self._tp_click_method)

        self._layout.addWidget(tp_grp)

        # ── Souris ────────────────────────────────────────────────────────────
        ms_grp, ms_form = _grp("Souris")

        self._ms_natural = QCheckBox("Défilement naturel")
        self._ms_natural.setToolTip("Inverse la direction du défilement de la molette.")
        ms_form.addRow(self._ms_natural)

        self._ms_accel_profile = QComboBox()
        self._ms_accel_profile.addItems(_ACCEL_PROFILES)
        self._ms_accel_profile.setToolTip(
            "flat : aucune accélération (recommandé pour les jeux / précision).\n"
            "adaptive : accélération selon la vitesse."
        )
        ms_form.addRow(_lbl("Profil d'accélération"), self._ms_accel_profile)

        self._ms_accel_speed = QDoubleSpinBox()
        self._ms_accel_speed.setRange(-1.0, 1.0)
        self._ms_accel_speed.setSingleStep(0.1)
        self._ms_accel_speed.setDecimals(2)
        self._ms_accel_speed.setValue(0.0)
        self._ms_accel_speed.setToolTip("Vitesse d'accélération de la souris (-1.0 à 1.0).")
        ms_form.addRow(_lbl("Vitesse (-1.0 à 1.0)"), self._ms_accel_speed)

        self._ms_scroll_factor = QDoubleSpinBox()
        self._ms_scroll_factor.setRange(0.0, 10.0)
        self._ms_scroll_factor.setSingleStep(0.1)
        self._ms_scroll_factor.setDecimals(2)
        self._ms_scroll_factor.setValue(1.0)
        self._ms_scroll_factor.setToolTip(
            "Multiplie la vitesse de défilement de la molette.\n"
            "1.0 = vitesse normale | 2.0 = double vitesse."
        )
        ms_form.addRow(_lbl("Facteur de défilement"), self._ms_scroll_factor)

        self._layout.addWidget(ms_grp)

        # ── Focus / Comportement ──────────────────────────────────────────────
        beh_grp, beh_form = _grp("Focus et comportement")

        self._focus_follows_mouse = QCheckBox("Focus suit la souris")
        self._focus_follows_mouse.setToolTip(
            "La fenêtre sous le pointeur reçoit automatiquement le focus.\n"
            "Pas besoin de cliquer pour activer une fenêtre."
        )
        beh_form.addRow(self._focus_follows_mouse)

        self._focus_follows_mouse_max = QDoubleSpinBox()
        self._focus_follows_mouse_max.setRange(0, 9999)
        self._focus_follows_mouse_max.setDecimals(0)
        self._focus_follows_mouse_max.setSuffix(" %")
        self._focus_follows_mouse_max.setValue(0)
        self._focus_follows_mouse_max.setSpecialValueText("illimité")
        self._focus_follows_mouse_max.setToolTip(
            "Délai maximal entre le survol de la souris et le changement de focus (ms).\n"
            "0 = aucune limite."
        )
        beh_form.addRow(_lbl("Délai max. focus-follows-mouse"), self._focus_follows_mouse_max)

        self._ws_back_forth = QCheckBox("Retour automatique entre espaces de travail")
        self._ws_back_forth.setToolTip(
            "Si vous allez vers l'espace actif, revient à l'espace précédent.\n"
            "Pratique pour alterner rapidement entre deux espaces."
        )
        beh_form.addRow(self._ws_back_forth)

        self._layout.addWidget(beh_grp)

    # ── données ───────────────────────────────────────────────────────────────

    def load(self, nodes):
        inp = self._find(nodes, "input")
        if inp is None:
            return

        # Clavier
        kb = inp.child("keyboard")
        if kb:
            xkb = kb.child("xkb")
            if xkb:
                self._kb_layout.setText(str(xkb.arg_node("layout", "")))
                self._kb_variant.setText(str(xkb.arg_node("variant", "")))
                self._kb_model.setText(str(xkb.arg_node("model", "")))
                self._kb_options.setText(str(xkb.arg_node("options", "")))
            self._numlock.setChecked(kb.has_child("numlock"))
            rep = kb.child("repeat-delay")
            if rep:
                self._repeat_delay.setValue(float(rep.first_arg(0)))
            rate = kb.child("repeat-rate")
            if rate:
                self._repeat_rate.setValue(float(rate.first_arg(0)))

        # Pavé tactile
        tp = inp.child("touchpad")
        if tp:
            self._tp_tap.setChecked(tp.has_child("tap"))
            self._tp_natural.setChecked(tp.has_child("natural-scroll"))
            self._tp_dwt.setChecked(tp.has_child("dwt"))
            self._tp_dwmouse.setChecked(tp.has_child("dwmouse"))
            self._tp_middle.setChecked(tp.has_child("middle-emulation"))
            tm = tp.child("tap-button-map")
            if tm:
                idx = self._tp_tap_map.findText(str(tm.first_arg("")))
                if idx > 0:
                    self._tp_tap_map.setCurrentIndex(idx)
            ap = tp.child("accel-profile")
            if ap:
                idx = self._tp_accel_profile.findText(str(ap.first_arg("")))
                if idx > 0:
                    self._tp_accel_profile.setCurrentIndex(idx)
            sp = tp.child("accel-speed")
            if sp:
                self._tp_accel_speed.setValue(float(sp.first_arg(0.0)))
            sm = tp.child("scroll-method")
            if sm:
                idx = self._tp_scroll_method.findText(str(sm.first_arg("")))
                if idx > 0:
                    self._tp_scroll_method.setCurrentIndex(idx)
            cm = tp.child("click-method")
            if cm:
                idx = self._tp_click_method.findText(str(cm.first_arg("")))
                if idx > 0:
                    self._tp_click_method.setCurrentIndex(idx)

        # Souris
        ms = inp.child("mouse")
        if ms:
            self._ms_natural.setChecked(ms.has_child("natural-scroll"))
            ap = ms.child("accel-profile")
            if ap:
                idx = self._ms_accel_profile.findText(str(ap.first_arg("")))
                if idx > 0:
                    self._ms_accel_profile.setCurrentIndex(idx)
            sp = ms.child("accel-speed")
            if sp:
                self._ms_accel_speed.setValue(float(sp.first_arg(0.0)))
            sf = ms.child("scroll-factor")
            if sf:
                self._ms_scroll_factor.setValue(float(sf.first_arg(1.0)))

        # Comportement
        self._focus_follows_mouse.setChecked(inp.has_child("focus-follows-mouse"))
        ffm = inp.child("focus-follows-mouse")
        if ffm:
            max_ms = ffm.prop("max-scroll-amount", None)
            if max_ms is not None:
                self._focus_follows_mouse_max.setValue(float(str(max_ms).rstrip("%px")))
        self._ws_back_forth.setChecked(inp.has_child("workspace-auto-back-and-forth"))

    def to_kdl(self) -> str:
        lines = ["input {"]

        # Clavier
        lines.append("    keyboard {")
        xkb_lines = []
        if self._kb_layout.text().strip():
            xkb_lines.append(f'        layout "{self._kb_layout.text().strip()}"')
        if self._kb_variant.text().strip():
            xkb_lines.append(f'        variant "{self._kb_variant.text().strip()}"')
        if self._kb_model.text().strip():
            xkb_lines.append(f'        model "{self._kb_model.text().strip()}"')
        if self._kb_options.text().strip():
            xkb_lines.append(f'        options "{self._kb_options.text().strip()}"')
        if xkb_lines:
            lines.append("        xkb {")
            lines.extend(xkb_lines)
            lines.append("        }")
        if self._numlock.isChecked():
            lines.append("        numlock")
        if self._repeat_delay.value() > 0:
            lines.append(f"        repeat-delay {int(self._repeat_delay.value())}")
        if self._repeat_rate.value() > 0:
            lines.append(f"        repeat-rate {int(self._repeat_rate.value())}")
        lines.append("    }")

        # Pavé tactile
        lines.append("    touchpad {")
        if self._tp_tap.isChecked():
            lines.append("        tap")
        if self._tp_tap_map.currentIndex() > 0:
            lines.append(f'        tap-button-map "{self._tp_tap_map.currentText()}"')
        if self._tp_natural.isChecked():
            lines.append("        natural-scroll")
        if self._tp_dwt.isChecked():
            lines.append("        dwt")
        if self._tp_dwmouse.isChecked():
            lines.append("        dwmouse")
        if self._tp_middle.isChecked():
            lines.append("        middle-emulation")
        if self._tp_accel_profile.currentIndex() > 0:
            lines.append(f'        accel-profile "{self._tp_accel_profile.currentText()}"')
        if self._tp_accel_speed.value() != 0.0:
            lines.append(f"        accel-speed {self._tp_accel_speed.value():.2f}")
        if self._tp_scroll_method.currentIndex() > 0:
            lines.append(f'        scroll-method "{self._tp_scroll_method.currentText()}"')
        if self._tp_click_method.currentIndex() > 0:
            lines.append(f'        click-method "{self._tp_click_method.currentText()}"')
        lines.append("    }")

        # Souris
        lines.append("    mouse {")
        if self._ms_natural.isChecked():
            lines.append("        natural-scroll")
        if self._ms_accel_profile.currentIndex() > 0:
            lines.append(f'        accel-profile "{self._ms_accel_profile.currentText()}"')
        if self._ms_accel_speed.value() != 0.0:
            lines.append(f"        accel-speed {self._ms_accel_speed.value():.2f}")
        if self._ms_scroll_factor.value() != 1.0:
            lines.append(f"        scroll-factor {self._ms_scroll_factor.value():.2f}")
        lines.append("    }")

        # Comportement
        if self._focus_follows_mouse.isChecked():
            max_val = int(self._focus_follows_mouse_max.value())
            if max_val > 0:
                lines.append(f'    focus-follows-mouse max-scroll-amount="{max_val}%"')
            else:
                lines.append("    focus-follows-mouse")
        if self._ws_back_forth.isChecked():
            lines.append("    workspace-auto-back-and-forth")

        lines.append("}")
        return "\n".join(lines) + "\n"
