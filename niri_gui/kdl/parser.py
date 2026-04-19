"""
Parser KDL minimal pour les fichiers de configuration Niri.
Gère le sous-ensemble de KDL utilisé par Niri.
"""

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class KDLNode:
    name: str
    args: List[Any] = field(default_factory=list)
    props: Dict[str, Any] = field(default_factory=dict)
    children: Optional[List["KDLNode"]] = None
    disabled: bool = False

    # ── helpers ──────────────────────────────────────────────────────────────

    def child(self, name: str) -> Optional["KDLNode"]:
        if not self.children:
            return None
        for c in self.children:
            if c.name == name:
                return c
        return None

    def children_named(self, name: str) -> List["KDLNode"]:
        if not self.children:
            return []
        return [c for c in self.children if c.name == name]

    def has_child(self, name: str) -> bool:
        return self.child(name) is not None

    def prop(self, key: str, default: Any = None) -> Any:
        return self.props.get(key, default)

    def first_arg(self, default: Any = None) -> Any:
        return self.args[0] if self.args else default

    def flag(self, name: str) -> bool:
        """True si un nœud enfant sans valeur portant ce nom existe."""
        n = self.child(name)
        return n is not None and not n.args and not n.props

    def arg_node(self, name: str, default: Any = None) -> Any:
        """Retourne le premier argument du premier enfant portant ce nom."""
        n = self.child(name)
        if n is None:
            return default
        return n.first_arg(default)


def parse_kdl(text: str) -> List[KDLNode]:
    return _Parser(text).parse_document()


# ─────────────────────────────────────────────────────────────────────────────

class _Parser:
    def __init__(self, text: str):
        self.text = text
        self.pos = 0

    # ── public ───────────────────────────────────────────────────────────────

    def parse_document(self) -> List[KDLNode]:
        return self._parse_nodes(top_level=True)

    # ── core ─────────────────────────────────────────────────────────────────

    def _parse_nodes(self, top_level: bool = False) -> List[KDLNode]:
        nodes: List[KDLNode] = []
        while self.pos < len(self.text):
            self._skip_hws()
            if self.pos >= len(self.text):
                break
            c = self.text[self.pos]
            if c == "}":
                if not top_level:
                    break
                self.pos += 1
                continue
            if c in ";\n\r":
                self.pos += 1
                continue
            # slashdash node comment  /-
            disabled = False
            if self.text[self.pos : self.pos + 2] == "/-":
                disabled = True
                self.pos += 2
                self._skip_hws()
            node = self._parse_node(disabled)
            if node is not None:
                nodes.append(node)
        return nodes

    def _parse_node(self, disabled: bool = False) -> Optional[KDLNode]:
        name = self._parse_ident()
        if name is None:
            return None
        node = KDLNode(name=name, disabled=disabled)
        while self.pos < len(self.text):
            self._skip_hws()
            if self.pos >= len(self.text):
                break
            c = self.text[self.pos]
            if c in "\n\r":
                self.pos += 1
                break
            if c == ";":
                self.pos += 1
                break
            if c == "}":
                break
            if c == "{":
                self.pos += 1
                self._skip_ws()
                node.children = self._parse_children()
                self._skip_hws()
                if self.pos < len(self.text) and self.text[self.pos] == "\n":
                    self.pos += 1
                break
            # slashdash value/prop comment
            if self.text[self.pos : self.pos + 2] == "/-":
                self.pos += 2
                self._skip_hws()
                self._parse_entry()  # consume and discard
                continue
            entry = self._parse_entry()
            if isinstance(entry, tuple):
                node.props[entry[0]] = entry[1]
            elif entry is not None:
                node.args.append(entry)
        return node

    def _parse_children(self) -> List[KDLNode]:
        nodes: List[KDLNode] = []
        while self.pos < len(self.text):
            self._skip_ws()
            if self.pos >= len(self.text):
                break
            c = self.text[self.pos]
            if c == "}":
                self.pos += 1
                break
            if c in ";\n\r":
                self.pos += 1
                continue
            disabled = False
            if self.text[self.pos : self.pos + 2] == "/-":
                disabled = True
                self.pos += 2
                self._skip_hws()
            node = self._parse_node(disabled)
            if node is not None:
                nodes.append(node)
        return nodes

    # ── value / entry parsing ─────────────────────────────────────────────────

    def _parse_entry(self):
        """Retourne (key, value) pour une propriété, ou value pour un argument."""
        if self.pos >= len(self.text):
            return None
        c = self.text[self.pos]

        if c == '"':
            return self._parse_quoted()
        if c == "r" and self.pos + 1 < len(self.text) and self.text[self.pos + 1] == "#":
            return self._parse_raw()

        # Identifiant ou nombre : lire jusqu'au prochain délimiteur
        m = re.match(r'[^\s=\{\};";\n\r]+', self.text[self.pos :])
        if not m:
            self.pos += 1
            return None
        token = m.group(0)
        after = self.pos + len(token)

        # Propriété key=value ?
        if after < len(self.text) and self.text[after] == "=":
            self.pos = after + 1
            val = self._parse_value()
            return (token, val)

        self.pos += len(token)
        return self._coerce(token)

    def _parse_value(self):
        if self.pos >= len(self.text):
            return None
        c = self.text[self.pos]
        if c == '"':
            return self._parse_quoted()
        if c == "r" and self.pos + 1 < len(self.text) and self.text[self.pos + 1] == "#":
            return self._parse_raw()
        m = re.match(r'[^\s\{\};";\n\r]+', self.text[self.pos :])
        if not m:
            return None
        token = m.group(0)
        self.pos += len(token)
        return self._coerce(token)

    def _coerce(self, token: str):
        if token == "true":
            return True
        if token == "false":
            return False
        if token == "null":
            return None
        try:
            if re.match(r"^-?\d+$", token):
                return int(token)
            return float(token)
        except ValueError:
            return token

    def _parse_quoted(self) -> str:
        self.pos += 1  # "
        buf = []
        while self.pos < len(self.text) and self.text[self.pos] != '"':
            if self.text[self.pos] == "\\":
                self.pos += 1
                if self.pos < len(self.text):
                    esc = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", '"': '"'}
                    buf.append(esc.get(self.text[self.pos], self.text[self.pos]))
                    self.pos += 1
            else:
                buf.append(self.text[self.pos])
                self.pos += 1
        if self.pos < len(self.text):
            self.pos += 1  # closing "
        return "".join(buf)

    def _parse_raw(self) -> str:
        self.pos += 1  # r
        hashes = 0
        while self.pos < len(self.text) and self.text[self.pos] == "#":
            hashes += 1
            self.pos += 1
        if self.pos < len(self.text) and self.text[self.pos] == '"':
            self.pos += 1
        end_marker = '"' + "#" * hashes
        end = self.text.find(end_marker, self.pos)
        if end >= 0:
            val = self.text[self.pos : end]
            self.pos = end + len(end_marker)
            return val
        return ""

    def _parse_ident(self) -> Optional[str]:
        if self.pos >= len(self.text):
            return None
        if self.text[self.pos] == '"':
            return self._parse_quoted()
        m = re.match(r'[^\s=\{\};";\n\r][^\s=\{\};";\n\r]*', self.text[self.pos :])
        if m:
            val = m.group(0)
            # Ne pas traiter comme identifiant un nombre pur
            if not re.match(r"^-?\d", val):
                self.pos += len(val)
                return val
        return None

    # ── whitespace ───────────────────────────────────────────────────────────

    def _skip_hws(self):
        """Saute espaces/tabs et commentaires (pas les sauts de ligne)."""
        while self.pos < len(self.text):
            c = self.text[self.pos]
            if c in " \t":
                self.pos += 1
            elif self.text[self.pos : self.pos + 2] == "//":
                while self.pos < len(self.text) and self.text[self.pos] not in "\n\r":
                    self.pos += 1
            elif self.text[self.pos : self.pos + 2] == "/*":
                end = self.text.find("*/", self.pos + 2)
                self.pos = (end + 2) if end >= 0 else len(self.text)
            else:
                break

    def _skip_ws(self):
        """Saute tout (espaces, sauts de ligne, commentaires)."""
        while self.pos < len(self.text):
            c = self.text[self.pos]
            if c in " \t\n\r":
                self.pos += 1
            elif self.text[self.pos : self.pos + 2] == "//":
                while self.pos < len(self.text) and self.text[self.pos] not in "\n\r":
                    self.pos += 1
            elif self.text[self.pos : self.pos + 2] == "/*":
                end = self.text.find("*/", self.pos + 2)
                self.pos = (end + 2) if end >= 0 else len(self.text)
            else:
                break
