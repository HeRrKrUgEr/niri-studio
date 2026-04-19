"""
Gestionnaire des fichiers de configuration Niri.
Gère lecture, sauvegarde (avec backup .bak) et rechargement de Niri.
"""

import shutil
import subprocess
from pathlib import Path
from typing import List

CONFIG_DIR = Path.home() / ".config" / "niri" / "cfg"


class ConfigManager:
    def __init__(self):
        self.config_dir = CONFIG_DIR
        self.config_dir.mkdir(parents=True, exist_ok=True)

    def read_file(self, filename: str) -> str:
        path = self.config_dir / filename
        if path.exists():
            return path.read_text(encoding="utf-8")
        return ""

    def write_file(self, filename: str, content: str) -> None:
        path = self.config_dir / filename
        if path.exists():
            backup = path.with_suffix(path.suffix + ".bak")
            shutil.copy2(path, backup)
        path.write_text(content, encoding="utf-8")

    def list_files(self) -> List[str]:
        return sorted(p.name for p in self.config_dir.glob("*.kdl"))

    def reload_niri(self) -> tuple[bool, str]:
        """Recharge la configuration Niri. Retourne (succès, message)."""
        try:
            result = subprocess.run(
                ["niri", "msg", "action", "load-config-file"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode == 0:
                return True, "Configuration rechargée avec succès."
            return False, result.stderr.strip() or "Erreur inconnue."
        except FileNotFoundError:
            return False, "Commande 'niri' introuvable."
        except subprocess.TimeoutExpired:
            return False, "Délai d'attente dépassé."
        except Exception as exc:
            return False, str(exc)

    def get_supplementary_nodes(self):
        """
        Lit basicsettings.kdl (et éventuellement config.kdl inline) pour
        retourner les nœuds de configuration supplémentaires.
        Ces fichiers sont chargés APRÈS les cfg/ donc leurs valeurs priment.
        """
        from niri_gui.kdl.parser import parse_kdl
        nodes = []
        for fname in ("basicsettings.kdl",):
            p = self.config_dir.parent / fname
            if p.exists():
                try:
                    nodes.extend(parse_kdl(p.read_text(encoding="utf-8")))
                except Exception:
                    pass
        return nodes

    def get_niri_outputs(self) -> List[dict]:
        """
        Interroge `niri msg outputs` et retourne la liste des moniteurs
        avec leurs modes disponibles.
        """
        outputs = []
        try:
            result = subprocess.run(
                ["niri", "msg", "outputs"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode != 0:
                return outputs
            outputs = _parse_niri_outputs(result.stdout)
        except Exception:
            pass
        return outputs


# ─── parseur de `niri msg outputs` ────────────────────────────────────────────

def _parse_niri_outputs(text: str) -> List[dict]:
    outputs = []
    current: dict | None = None
    for line in text.splitlines():
        # Nouvelle sortie : Output "description" (connector)
        m_out = __import__("re").match(r'^Output "(.+)" \((.+)\)', line.strip())
        if m_out:
            if current:
                outputs.append(current)
            current = {
                "description": m_out.group(1),
                "connector": m_out.group(2),
                "current_mode": "",
                "modes": [],
                "vrr_supported": False,
                "scale": 1.0,
                "position": {"x": 0, "y": 0},
                "transform": "normal",
            }
            continue
        if current is None:
            continue
        s = line.strip()
        if s.startswith("Current mode:"):
            current["current_mode"] = s.split(":", 1)[1].strip().split(" ")[0]
        elif s.startswith("Variable refresh rate: supported"):
            current["vrr_supported"] = True
        elif s.startswith("Scale:"):
            try:
                current["scale"] = float(s.split(":", 1)[1].strip())
            except ValueError:
                pass
        elif s.startswith("Logical position:"):
            parts = s.split(":", 1)[1].strip().split(",")
            try:
                current["position"] = {"x": int(parts[0].strip()), "y": int(parts[1].strip())}
            except (ValueError, IndexError):
                pass
        elif s.startswith("Transform:"):
            current["transform"] = s.split(":", 1)[1].strip()
        elif s.startswith("Available modes:"):
            pass
        elif s and not s.startswith("Physical") and not s.startswith("Logical size"):
            # Lignes de modes : "1920x1080@60.000 (current, preferred)"
            m_mode = __import__("re").match(r"(\d+x\d+@[\d.]+)", s)
            if m_mode:
                current["modes"].append(m_mode.group(1))
    if current:
        outputs.append(current)
    return outputs
