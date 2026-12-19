"""validation/checks/export.py - Validate generated export freshness."""

from collections.abc import Iterable, Mapping
from typing import cast

from se_theory_reference_kit.base.results import CheckResult, failure, ok, partial
from se_theory_reference_kit.export.engine import export_registries
from se_theory_reference_kit.reference.registry import (
    ReferenceRegistry,
    build_registry_from_config,
)
from se_theory_reference_kit.validation.context import ReferenceRunContext
from se_theory_reference_kit.validation.registry import Check

__all__ = ["CHECK", "CHECK_ID", "check_exports_current"]

CHECK_ID = "reference.exports"


def check_exports_current(context: ReferenceRunContext) -> Iterable[CheckResult]:
    """Verify generated export artifacts are current."""
    if not context.export_specs:
        return [partial(CHECK_ID, "no export specs declared")]

    registry = build_registry_from_config(context.repo_root, context.config)

    missing = _missing_source_tables(context, registry)
    if missing:
        return missing

    namespace = _reference_namespace(context)

    results = export_registries(
        specs=context.export_specs,
        registry=registry,
        repo_root=context.repo_root,
        reference_root=context.repo_root / context.config.reference_dir_name,
        output_root=context.repo_root / context.config.generated_data_dir,
        repo_slug=context.config.repo_slug,
        reference_namespace=namespace,
        check=True,
    )

    findings: list[CheckResult] = []
    for result in results:
        if not result.current:
            artifact_id = result.output_path.name

            findings.append(
                failure(
                    CHECK_ID,
                    "generated export artifact is stale",
                    artifact_id=artifact_id,
                    path=result.output_path,
                )
            )

    if findings:
        return findings

    return [ok(CHECK_ID, "generated export artifacts are current")]


def _missing_source_tables(
    context: ReferenceRunContext,
    registry: ReferenceRegistry,
) -> list[CheckResult]:
    """Return failures for export specs that would silently drop entries.

    A source artifact fails when its expected table is absent while it holds
    entry tables under another name, for example [trace.<id>] where
    [traceability.<id>] is expected. An artifact with no entry tables at all
    is an intentionally empty registry and passes.

    WHY: A missing table exports as an empty list, which a freshness check
    alone cannot distinguish from a registry that is intentionally empty.
    """
    reference_root = context.repo_root / context.config.reference_dir_name
    findings: list[CheckResult] = []

    for spec in context.export_specs:
        source_path = (reference_root / spec.source_name).resolve()
        artifact = next(
            (a for a in registry.artifacts if a.path.resolve() == source_path),
            None,
        )
        if artifact is None or spec.source_table in artifact.data:
            continue

        other_tables = _entry_table_names(artifact.data)
        if not other_tables:
            continue

        findings.append(
            failure(
                CHECK_ID,
                f"export source has no [{spec.source_table}.<id>] tables "
                f"but has entries under {', '.join(f'[{t}.<id>]' for t in other_tables)}",
                artifact_id=spec.output_name,
                path=artifact.path,
                detail={
                    "source_table": spec.source_table,
                    "entry_tables": list(other_tables),
                },
            )
        )

    return findings


def _entry_table_names(document: Mapping[str, object]) -> tuple[str, ...]:
    """Return top-level tables, other than [meta], whose values are all tables."""
    names: list[str] = []

    for key, value in document.items():
        if key == "meta" or not isinstance(value, Mapping) or not value:
            continue
        entries = cast("Mapping[str, object]", value)
        if all(isinstance(item, Mapping) for item in entries.values()):
            names.append(key)

    return tuple(sorted(names))


def _reference_namespace(context: ReferenceRunContext) -> str:
    """Return configured reference namespace or derived default."""
    if context.config.reference_namespace:
        return context.config.reference_namespace

    return f"se.{context.config.artifact_slug.replace('-', '_')}"


CHECK = Check(
    check_id=CHECK_ID,
    title="Generated export artifacts are current",
    run=check_exports_current,
)
