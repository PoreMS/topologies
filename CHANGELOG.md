# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- The Zenodo DOI in the README.

## [1.0.0] - 2026-12-18

First version of the collection.

### Added

- GROMACS topologies (`.top`/`.itp`) and structures (`.gro`) of solvents,
  reactants, products, catalysts, cyclodextrins, ions and surface groups
  for simulations of silica pores with PoreMS and PoreSim.
- `meta.yml` in every molecule folder with the molecule name, force field,
  origin, net charge and references of each topology.
- The molecule catalog in the README, generated from the `meta.yml` files
  with `tools/catalog.py`.
- `tools/check.py`, which checks the topologies against `meta.yml` and their
  structure files, and the helpers `tools/charge.py`, `tools/neutralize.py`
  and `tools/amber_to_gro.py`.
- Tests, `pyproject.toml` for [uv](https://docs.astral.sh/uv/), ruff and
  pytest.
- GitHub Actions: `ci.yml` with lint, tests and the topology check, and
  Dependabot updates for GitHub Actions and uv.
- `CITATION.cff` and `.gitignore`.

[Unreleased]: https://github.com/PoreMS/topologies/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/PoreMS/topologies/releases/tag/v1.0.0
