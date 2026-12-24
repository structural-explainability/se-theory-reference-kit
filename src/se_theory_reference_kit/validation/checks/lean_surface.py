"""validation/checks/lean_surface.py - Validate reference names against Lean source."""

from collections.abc import Iterable
from pathlib import Path

from se_theory_reference_kit.base.errors import PathResolutionError
from se_theory_reference_kit.base.io import read_text
from se_theory_reference_kit.base.results import CheckResult, failure, ok, partial
from se_theory_reference_kit.lean.modules import lean_module_to_relative_path
from se_theory_reference_kit.lean.names import declared_names
from se_theory_reference_kit.lean.surface import missing_expected_surface_symbols
from se_theory_reference_kit.reference.registry import (
    SURFACE_KINDS,
    ReferenceRegistry,
    build_registry_from_config,
    registered_lean_symbols,
    section_entries,
)
from se_theory_reference_kit.validation.context import ReferenceRunContext
from se_theory_reference_kit.validation.registry import Check

__all__ = ["CHECK", "CHECK_ID", "check_lean_surface"]

CHECK_ID = "lean.surface"


def check_lean_surface(context: ReferenceRunContext) -> Iterable[CheckResult]:
    """Verify public Lean symbols are registered and declared in Lean source."""
    expected = context.surface.all_symbols
    if not expected:
        return [partial(CHECK_ID, "no public surface symbols declared")]

    registry = build_registry_from_config(context.repo_root, context.config)
    missing = missing_expected_surface_symbols(
        surface=context.surface,
        registered=registered_lean_symbols(registry),
    )
    failures = [
        failure(
            CHECK_ID,
            f"expected public Lean symbol is not registered: {symbol}",
            detail={"lean_symbol": symbol},
        )
        for symbol in sorted(missing)
    ]
    failures.extend(_undeclared_symbols(context.repo_root, registry))

    if failures:
        return failures

    return [
        ok(
            CHECK_ID,
            f"all {len(expected)} public Lean symbols are declared in their source modules",
        )
    ]


def _undeclared_symbols(
    repo_root: Path, registry: ReferenceRegistry
) -> Iterable[CheckResult]:
    """Report each registered symbol that its Lean source does not declare."""
    # WHY: Many symbols share a module, so each Lean file is read once.
    names_by_module: dict[str, set[str] | None] = {}

    for symbol, module in _symbols_with_modules(registry):
        if module not in names_by_module:
            names_by_module[module] = _names_in_module(repo_root, module)
        names = names_by_module[module]
        if names is None:
            reason = f"source module not found: {module or '(none given)'}"
        elif symbol not in names:
            reason = f"not declared in {module}"
        else:
            continue
        yield failure(
            CHECK_ID,
            f"{symbol} is listed in a reference artifact but {reason}",
            detail={"lean_symbol": symbol, "source_module": module},
        )


def _symbols_with_modules(registry: ReferenceRegistry) -> Iterable[tuple[str, str]]:
    """Return each public Lean symbol with the source module listed for it."""
    for artifact in registry.artifacts:
        if artifact.kind not in SURFACE_KINDS:
            continue
        for entry in section_entries(artifact.data, artifact.kind).values():
            if symbol := entry.get("lean_symbol"):
                yield str(symbol), str(entry.get("source_module") or "")


def _names_in_module(repo_root: Path, module: str) -> set[str] | None:
    """Return the names a Lean module declares, or None if it has no source file."""
    try:
        path = repo_root / lean_module_to_relative_path(module)
    except PathResolutionError:
        return None
    return declared_names(read_text(path)) if path.is_file() else None


CHECK = Check(
    check_id=CHECK_ID,
    title="Public Lean symbols are registered and declared in Lean source",
    run=check_lean_surface,
)
