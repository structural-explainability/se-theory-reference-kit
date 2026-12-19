"""Verify preservation of traceability entries during registry export."""

from pathlib import Path

from se_theory_reference_kit.base import CheckStatus
from se_theory_reference_kit.declarations.config import TheoryReferenceConfig
from se_theory_reference_kit.declarations.export_spec import ExportSpec
from se_theory_reference_kit.declarations.surface import SurfaceSymbols
from se_theory_reference_kit.export.engine import build_registry_payload
from se_theory_reference_kit.validation.checks.export import check_exports_current
from se_theory_reference_kit.validation.context import ReferenceRunContext


def test_traceability_export_preserves_entries(tmp_path: Path) -> None:
    """Export trace tables without losing entries or changing their identifiers."""
    config = {
        "repository": {"theory": "example"},
        "surface_kinds": {
            "traceability": "traceability-registry.toml",
        },
        "export_map": {
            "traceability": "traceability-registry.json",
        },
    }

    specs = ExportSpec.specs_from_toml(config)

    assert len(specs) == 1
    spec = specs[0]

    document: dict[str, object] = {
        "trace": {
            "EX.TRACE.001": {"order": 1},
            "EX.TRACE.002": {"order": 2},
        },
    }

    payload = build_registry_payload(
        spec=spec,
        document=document,
        source_path=tmp_path / "reference" / spec.source_name,
        repo_root=tmp_path,
        repo_slug="se-theory-example",
        reference_namespace="EX",
    )

    assert payload["traceability"] == [
        {"id": "EX.TRACE.001", "order": 1},
        {"id": "EX.TRACE.002", "order": 2},
    ]


def test_export_check_fails_when_source_table_is_missing(tmp_path: Path) -> None:
    """A declared kind whose source table is absent fails instead of exporting []."""
    root = tmp_path / "repo"
    (root / "reference").mkdir(parents=True)
    (root / "pyproject.toml").write_text("[project]\nname = 'x'\n", encoding="utf-8")
    (root / "reference" / "traceability-registry.toml").write_text(
        "[trace_typo.EX_TRACE_001]\norder = 1\n",
        encoding="utf-8",
    )
    spec = ExportSpec.specs_from_toml(
        {
            "repository": {"theory": "example"},
            "surface_kinds": {"traceability": "reference/traceability-registry.toml"},
            "export_map": {"traceability": "data/traceability-registry.json"},
        }
    )
    context = ReferenceRunContext(
        repo_root=root,
        config=TheoryReferenceConfig(
            repo_slug="se-theory-example",
            artifact_slug="example",
            lean_public_root="SE.Example",
            surface_kind_sources={
                "traceability": "reference/traceability-registry.toml",
            },
        ),
        surface=SurfaceSymbols(),
        export_specs=spec,
    )

    results = list(check_exports_current(context))

    assert [r.status for r in results] == [CheckStatus.FAIL]
    assert "[trace.<id>]" in results[0].message
    assert "[trace_typo.<id>]" in results[0].message


def test_export_check_allows_an_intentionally_empty_registry(tmp_path: Path) -> None:
    """A registry with only [meta] and comments is empty on purpose, not a mismatch."""
    root = tmp_path / "repo"
    (root / "reference").mkdir(parents=True)
    (root / "pyproject.toml").write_text("[project]\nname = 'x'\n", encoding="utf-8")
    (root / "reference" / "axioms.toml").write_text(
        '[meta]\nartifact = "axioms"\n# The formalization declares no axioms.\n',
        encoding="utf-8",
    )
    config = TheoryReferenceConfig(
        repo_slug="se-theory-example",
        artifact_slug="example",
        lean_public_root="SE.Example",
        surface_kind_sources={"axiom": "reference/axioms.toml"},
    )
    context = ReferenceRunContext(
        repo_root=root,
        config=config,
        surface=SurfaceSymbols(),
        export_specs=ExportSpec.specs_from_toml(
            {
                "repository": {"theory": "example"},
                "surface_kinds": {"axiom": "reference/axioms.toml"},
                "export_map": {"axiom": "data/axiom-registry.json"},
            }
        ),
    )

    results = list(check_exports_current(context))

    assert all("export source has no" not in r.message for r in results)
