"""tests/test_lean_surface.py - Reference names checked against Lean source."""

from pathlib import Path

import pytest

from se_theory_reference_kit.base import CheckResult, CheckStatus
from se_theory_reference_kit.declarations.config import TheoryReferenceConfig
from se_theory_reference_kit.lean.names import declared_names
from se_theory_reference_kit.reference.registry import build_surface_symbols
from se_theory_reference_kit.validation.checks.lean_surface import check_lean_surface
from se_theory_reference_kit.validation.context import ReferenceRunContext

LEAN = """/- A comment /- inside -/ def Hidden : Prop := True -/
module
namespace SE.Example

@[expose] public section
-- def AlsoHidden : Prop := True
def Kept : Prop := True
def quoted : String := "
def InText : Prop := True"
end

section Named.Part
@[simp] public theorem kept_iff : Kept ↔ True := by simp [Kept]
end Named.Part

namespace Inner
mutual
inductive A where | a
end
private def secret : Nat := 0
structure «Odd name» where
end Inner

theorem Inner.dotted' : True := trivial
def _root_.Top : Prop := True
end SE.Example
public abbrev Outside₁ : Prop := True
"""


def check(tmp_path: Path, symbol: str, module: str) -> list[CheckResult]:
    """Check one listed name against a small repository."""
    (tmp_path / "SE_MANIFEST.toml").write_text("", encoding="utf-8")
    (tmp_path / "SE").mkdir()
    (tmp_path / "SE/Example.lean").write_text(LEAN, encoding="utf-8")
    (tmp_path / "reference").mkdir()
    (tmp_path / "reference/predicates.toml").write_text(
        f'[predicate.One]\nlean_symbol = "{symbol}"\nsource_module = "{module}"\n',
        encoding="utf-8",
    )
    config = TheoryReferenceConfig(
        repo_slug="se-example",
        artifact_slug="example",
        lean_public_root="SE",
        surface_kind_sources={"predicate": "reference/predicates.toml"},
    )
    return list(
        check_lean_surface(
            ReferenceRunContext(
                repo_root=tmp_path,
                config=config,
                surface=build_surface_symbols(tmp_path, config),
            )
        )
    )


def test_declared_names_follow_lean_scopes() -> None:
    """Names carry their namespaces; comments, text, and private names are left out."""
    assert declared_names(LEAN) == {
        "SE.Example.Kept",
        "SE.Example.quoted",
        "SE.Example.kept_iff",
        "SE.Example.Inner.A",
        "SE.Example.Inner.«Odd name»",
        "SE.Example.Inner.dotted'",
        "Top",
        "Outside₁",
    }


def test_declared_name_passes(tmp_path: Path) -> None:
    """A listed name that Lean declares passes."""
    (result,) = check(tmp_path, "SE.Example.Kept", "SE.Example")
    assert result.status is CheckStatus.OK


@pytest.mark.parametrize(
    ("symbol", "module", "message"),
    [
        ("SE.Example.Renamed", "SE.Example", "not declared in SE.Example"),
        ("SE.Other.Kept", "SE.Example", "not declared in SE.Example"),
        ("SE.Example.Hidden", "SE.Example", "not declared in SE.Example"),
        ("SE.Example.Inner.secret", "SE.Example", "not declared in SE.Example"),
        ("SE.Example.Kept", "SE.Moved", "source module not found: SE.Moved"),
        ("SE.Example.Kept", "", "source module not found: (none given)"),
    ],
)
def test_undeclared_name_fails(
    tmp_path: Path, symbol: str, module: str, message: str
) -> None:
    """A listed name fails when its Lean source does not declare it."""
    (result,) = check(tmp_path, symbol, module)
    assert result.status is CheckStatus.FAIL
    assert symbol in result.message
    assert message in result.message
