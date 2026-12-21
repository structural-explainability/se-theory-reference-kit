# SE Theory: Reference Kit

[![PyPI](https://img.shields.io/pypi/v/se-theory-reference-kit?logo=pypi&label=pypi)](https://pypi.org/project/se-theory-reference-kit/)
[![Docs Site](https://img.shields.io/badge/docs-site-blue?logo=github)](https://structural-explainability.github.io/se-theory-reference-kit/)
[![Repo](https://img.shields.io/badge/repo-GitHub-black?logo=github)](https://github.com/structural-explainability/se-theory-reference-kit)
[![Python versions](https://img.shields.io/pypi/pyversions/se-theory-reference-kit?logo=python)](https://pypi.org/project/se-theory-reference-kit/)
[![uv managed](https://img.shields.io/badge/uv-managed-DE5FE9?logo=uv)](https://docs.astral.sh/uv/)
[![ty type checked](https://img.shields.io/badge/ty-type_checked-DE5FE9)](https://docs.astral.sh/ty/)
[![Zensical docs](https://img.shields.io/badge/Zensical-docs-blue)](https://zensical.org/)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](https://github.com/structural-explainability/se-theory-reference-kit/blob/main/LICENSE)

[![CI](https://github.com/structural-explainability/se-theory-reference-kit/actions/workflows/ci-python-zensical.yml/badge.svg?branch=main)](https://github.com/structural-explainability/se-theory-reference-kit/actions/workflows/ci-python-zensical.yml)
[![Docs-Deploy](https://github.com/structural-explainability/se-theory-reference-kit/actions/workflows/deploy-zensical.yml/badge.svg?branch=main)](https://github.com/structural-explainability/se-theory-reference-kit/actions/workflows/deploy-zensical.yml)
[![Pre-Release](https://github.com/structural-explainability/se-theory-reference-kit/actions/workflows/pre-release.yml/badge.svg?branch=main)](https://github.com/structural-explainability/se-theory-reference-kit/actions/workflows/pre-release.yml)
[![Release](https://github.com/structural-explainability/se-theory-reference-kit/actions/workflows/release-pypi.yml/badge.svg)](https://github.com/structural-explainability/se-theory-reference-kit/actions/workflows/release-pypi.yml)
[![Links](https://github.com/structural-explainability/se-theory-reference-kit/actions/workflows/links.yml/badge.svg?branch=main)](https://github.com/structural-explainability/se-theory-reference-kit/actions/workflows/links.yml)
[![Dependabot](https://img.shields.io/badge/Dependabot-enabled-brightgreen.svg)](https://github.com/structural-explainability/se-theory-reference-kit/security)

Inspect, validate, scaffold, and export reference artifacts
for [Structural Explainability](https://github.com/structural-explainability)
theory repositories.

## Overview

Structural Explainability theories are formalized in Lean.
Their reference artifacts make public definitions, theorems,
and relationships accessible to people and software.

The SE Theory Reference Kit provides shared tooling for
maintaining alignment between Lean declarations,
structured TOML reference artifacts,
generated JSON registries, and reference catalogs.

Each theory repository declares its own public Lean surface,
reference artifacts, and export specifications.

Lean source remains authoritative for formal semantics.

## Quick Start

Run with [uv](https://docs.astral.sh/uv/).
No project installation is required.

```shell
uvx se-theory-reference-kit@latest --help
```

From the root of a configured theory repository,
inspect its declarations and validate its reference artifacts.

```shell
uvx se-theory-reference-kit@latest inspect
uvx se-theory-reference-kit@latest validate --strict
```

## Commands

| Command    | Purpose                                              |
| ---------- | ---------------------------------------------------- |
| `inspect`  | Examine resolved theory reference declarations.      |
| `validate` | Check reference artifacts and declarations.          |
| `scaffold` | Scaffold reference artifacts from Lean declarations. |
| `export`   | Generate JSON reference artifacts.                   |
| `catalog`  | Generate the reference catalog.                      |

### Inspect

```shell
uvx se-theory-reference-kit@latest inspect
```

### Validate

```shell
uvx se-theory-reference-kit@latest validate
uvx se-theory-reference-kit@latest validate --strict
```

### Scaffold

Preview proposed changes before generating reference artifacts.

```shell
uvx se-theory-reference-kit@latest scaffold --dry-run
uvx se-theory-reference-kit@latest scaffold
```

### Export

Generate JSON reference artifacts or check whether existing
artifacts are current.

```shell
uvx se-theory-reference-kit@latest export
uvx se-theory-reference-kit@latest export --check
```

### Catalog

Generate the reference catalog or check whether the existing
catalog is current.

```shell
uvx se-theory-reference-kit@latest catalog
uvx se-theory-reference-kit@latest catalog --check
```

## Optional Installation

Install as a command-line tool.

```shell
uv tool install se-theory-reference-kit
```

Or add as a project dependency.

```shell
uv add se-theory-reference-kit
```

## Example Theory Repositories

- [Persistence](https://github.com/structural-explainability/se-theory-persistence)
- [Operational Identity](https://github.com/structural-explainability/se-theory-operational-identity)
- [Identity Regimes](https://github.com/structural-explainability/se-theory-identity-regimes)
- [Neutral Substrate](https://github.com/structural-explainability/se-theory-neutral-substrate)
- [Structural Assurability](https://github.com/structural-explainability/se-theory-structural-assurability)

---

## Authority Manifest

[.accountability/surfaces.toml](https://github.com/structural-explainability/se-theory-reference-kit/blob/main/.accountability/surfaces.toml)

## Changelog

[CHANGELOG.md](https://github.com/structural-explainability/se-theory-reference-kit/blob/main/CHANGELOG.md)

## Citation

[CITATION.cff](https://github.com/structural-explainability/se-theory-reference-kit/blob/main/CITATION.cff)

## Documentation

[SE Theory Reference Kit Documentation](https://structural-explainability.github.io/se-theory-reference-kit/)

## License

[Apache 2.0](https://github.com/structural-explainability/se-theory-reference-kit/blob/main/LICENSE)

## Repository Manifest

[SE_MANIFEST.toml](https://github.com/structural-explainability/se-theory-reference-kit/blob/main/SE_MANIFEST.toml)
