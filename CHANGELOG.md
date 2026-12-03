# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

First version of the collection.

### Added

- GROMACS topologies (`.top`/`.itp`) and structures (`.gro`) of solvents,
  reactants, products, catalysts, cyclodextrins, ions and surface groups
  for simulations of silica pores with PoreMS and PoreSim.
- `meta.yml` in every molecule folder with the molecule name, force field,
  origin, net charge and references of each topology, and the publications
  that used the molecule.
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
