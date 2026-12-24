"""lean/names.py - Find the full names of public Lean declarations."""

import re

__all__ = ["declared_names", "strip_comments"]

# OBS: This is source inspection, not a Lean parser. It follows namespaces,
#      sections, and mutual blocks, which is enough to build full names.

_COMMENT_START_RE = re.compile(r"""'\\?"'|"(?:\\.|[^"\\])*"|--[^\n]*|/-""", re.DOTALL)
_BLOCK_EDGE_RE = re.compile(r"/-|-/")

_PART = r"(?:«[^»\n]+»|[^\W\d][\w'!?]*)"
_NAME = rf"{_PART}(?:\.{_PART})*"
_PREFIX = (
    r"^\s*(?P<prefix>(?:@\[[^\]]*\]\s*|(?:public|private|protected|noncomputable"
    r"|partial|unsafe|nonrec|scoped|local|meta)\s+)*)"
)
_LINE_RE = re.compile(
    _PREFIX
    + rf"(?:(?P<scope>namespace|section|mutual|end)\b(?:[ \t]+(?P<label>{_NAME}))?"
    r"|(?:theorem|lemma|def|abbrev|structure|class\s+inductive|class\s+abbrev|class"
    rf"|inductive|axiom|opaque|instance)\s+(?P<name>{_NAME}))",
    re.MULTILINE,
)


def strip_comments(text: str) -> str:
    """Remove Lean comments and string contents, including nested comments."""
    kept: list[str] = []
    position = 0
    while match := _COMMENT_START_RE.search(text, position):
        kept.append(text[position : match.start()])
        position = match.end()
        if match.group() == "/-":
            position = _block_end(text, position)
        kept.append(" ")
    kept.append(text[position:])
    return "".join(kept)


def _block_end(text: str, position: int) -> int:
    """Return the position after a block comment whose start is already read."""
    depth = 1
    while depth and (match := _BLOCK_EDGE_RE.search(text, position)):
        depth += 1 if match.group() == "/-" else -1
        position = match.end()
    return len(text) if depth else position


def declared_names(text: str) -> set[str]:
    """Return the full names of the declarations in Lean source.

    Private declarations are left out because other modules cannot use them.

    Args:
        text: Lean source text.

    Returns:
        Full names, such as ``SE.Persistence.Generated``.
    """
    names: set[str] = set()
    # WHY: None marks a section or mutual block, which adds nothing to a name.
    scopes: list[str | None] = []

    for match in _LINE_RE.finditer(strip_comments(text)):
        name = match.group("name")
        if name is None:
            _update_scopes(scopes, match.group("scope"), match.group("label"))
        elif "private" not in match.group("prefix").split():
            names.add(_full_name(scopes, name))

    return names


def _update_scopes(scopes: list[str | None], scope: str, label: str | None) -> None:
    """Open or close namespaces, sections, and mutual blocks."""
    parts = re.findall(_PART, label) if label else [None]
    if scope == "end":
        del scopes[max(0, len(scopes) - len(parts)) :]
    elif scope == "namespace":
        scopes.extend(parts)
    else:
        scopes.extend([None] * len(parts))


def _full_name(scopes: list[str | None], name: str) -> str:
    """Join a declared name to its enclosing namespaces."""
    if name.startswith("_root_."):
        return name.removeprefix("_root_.")
    return ".".join([part for part in scopes if part is not None] + [name])
