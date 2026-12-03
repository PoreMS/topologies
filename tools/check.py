"""Check the topology collection.

Every folder that holds a ``.top`` or ``.itp`` file is a molecule folder and
needs a ``meta.yml``. For each topology listed there the check verifies that

- the file exists, and every topology of the folder is listed;
- ``molecule`` names the ``[ moleculetype ]`` of the file (a list if there
  are several);
- every charge is a number (no placeholder such as ``CHARGESI``);
- the net charge equals the recorded ``charge``, so a changed charge does not
  go unnoticed;
- a free molecule, that is one without silicon atoms, has an integer net
  charge;
- a group bound to the surface has the net charge +0.96 (single) or +0.64
  (geminal), plus a whole number for a charged group, or is marked with
  ``chargesi: true``: its charge was balanced with ``CHARGESI`` before;
- every periodic dihedral and improper (function 1, 4 or 9) has the phase 0
  or 180 degrees, as in GAFF and the other force fields here, and not the
  dihedral angle of the structure;
- the structure file, if one is given, has the same atoms in the same order.

A topology with a ``review`` note in ``meta.yml`` is known to need a look;
its problems are printed but do not fail the check.

Usage::

    python -m tools.check [ROOT]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

from tools.gromacs import read_gro, read_topology

TOPOLOGY_SUFFIXES = {".top", ".itp"}
SKIP_DIRS = {".git", ".github", ".venv", "tools", "tests", "LICENSES"}
#: "third-party" marks a file under the terms of its original source
LICENSES = {"CC-BY-4.0", "Apache-2.0", "third-party"}
CHARGE_TOL = 5e-4
#: net charge of a surface group bound by three (single) or two (geminal)
#: grid oxygens, see README.md
BOUND_CHARGES = (0.96, 0.64)


def molecule_dirs(root: Path) -> list[Path]:
    """All folders below ``root`` that contain a topology file."""
    dirs = {
        path.parent
        for path in root.rglob("*")
        if path.suffix in TOPOLOGY_SUFFIXES
        and not SKIP_DIRS.intersection(path.relative_to(root).parts)
    }
    return sorted(dirs)


def load_meta(folder: Path) -> dict:
    with (folder / "meta.yml").open(encoding="utf-8") as file:
        return yaml.safe_load(file) or {}


def _is_bound(topology) -> bool:
    """Whether the topology describes a group bound to the silica surface."""
    return any(t.lower() == "si" for t in topology.atomtypes) or any(
        atom.type.lower() == "si" for mol in topology.molecules for atom in mol.atoms
    )


#: function types of [ dihedrals ] whose third parameter is a phase
PERIODIC = {"1", "4", "9"}
PHASE_TOL = 1e-3


def odd_phases(molecule) -> list[str]:
    """Dihedrals of a molecule with a phase other than 0 or 180 degrees."""
    odd = []
    for fields in molecule.dihedrals:
        if len(fields) < 8 or fields[4] not in PERIODIC:
            continue
        try:
            phase = abs(float(fields[5])) % 180
        except ValueError:
            continue
        if min(phase, 180 - phase) > PHASE_TOL:
            odd.append("-".join(fields[:4]))
    return odd


def _fits_surface(charge: float) -> bool:
    """Whether a group with silicon has a charge that needs no explanation.

    That is +0.96 or +0.64 plus a non-negative integer for a group bound to
    the surface, or an integer for a free molecule with silicon (a silane).
    """
    if abs(charge - round(charge)) <= CHARGE_TOL:
        return True
    for base in BOUND_CHARGES:
        rest = charge - base
        if rest > -CHARGE_TOL and abs(rest - round(rest)) <= CHARGE_TOL:
            return True
    return False


def check_entry(folder: Path, entry: dict) -> list[str]:
    """Problems of one ``topologies`` entry of a ``meta.yml``."""
    problems = []
    name = entry.get("file")
    path = folder / str(name)
    if not name or not path.is_file():
        return [f"{name}: file listed in meta.yml does not exist"]

    if entry.get("license", "CC-BY-4.0") not in LICENSES:
        problems.append(f"{name}: unknown license {entry['license']!r}")

    topology = read_topology(path)
    if not topology.molecules:
        return [*problems, f"{name}: no [ moleculetype ] found"]

    names = [mol.name for mol in topology.molecules]
    recorded = entry.get("molecule")
    if recorded is None:
        problems.append(f"{name}: no molecule recorded, the file has {names}")
    elif (recorded if isinstance(recorded, list) else [recorded]) != names:
        problems.append(f"{name}: molecule is {names}, meta.yml says {recorded}")

    for mol in topology.molecules:
        if mol.placeholders:
            texts = ", ".join(sorted(set(mol.placeholders)))
            problems.append(f"{name}: charge of {mol.name} is not a number: {texts}")

    expected = entry.get("charge")
    charges = {mol.name: round(mol.charge, 4) for mol in topology.molecules}
    if expected is None:
        problems.append(f"{name}: no charge recorded, the file has {charges}")
    else:
        if not isinstance(expected, dict):
            expected = {topology.molecules[0].name: expected}
        for mol, charge in charges.items():
            if mol not in expected:
                problems.append(f"{name}: no charge recorded for {mol} ({charge})")
            elif abs(expected[mol] - charge) > CHARGE_TOL:
                problems.append(
                    f"{name}: net charge of {mol} is {charge}, "
                    f"meta.yml says {expected[mol]}"
                )

    chargesi = entry.get("chargesi", False)
    if not isinstance(chargesi, bool):
        problems.append(f"{name}: chargesi must be true or false, not {chargesi!r}")
    if not _is_bound(topology):
        if chargesi:
            problems.append(f"{name}: chargesi is set, but no silicon is bound")
        for mol, charge in charges.items():
            if abs(charge - round(charge)) > CHARGE_TOL:
                problems.append(f"{name}: free molecule {mol} has net charge {charge}")
    elif not chargesi and not any(mol.placeholders for mol in topology.molecules):
        for mol, charge in charges.items():
            if not _fits_surface(charge):
                problems.append(
                    f"{name}: bound group {mol} has net charge {charge}, "
                    "not +0.96 or +0.64; mark it with chargesi: true"
                )

    for mol in topology.molecules:
        odd = odd_phases(mol)
        if odd:
            problems.append(
                f"{name}: {len(odd)} dihedrals of {mol.name} have a phase other "
                f"than 0 or 180, the first {odd[0]}"
            )

    structure = entry.get("structure")
    if structure:
        problems += check_structure(folder / structure, topology)

    return problems


def check_structure(path: Path, topology) -> list[str]:
    """Compare the atoms of a structure file with a single-molecule topology."""
    if not path.is_file():
        return [f"{path.name}: structure file does not exist"]
    if len(topology.molecules) != 1:
        return []
    atoms = topology.molecules[0].atoms
    gro = read_gro(path)
    label = f"{path.name} vs {topology.path.name}"
    if len(gro) != len(atoms):
        return [
            f"{label}: {len(gro)} atoms in the structure, {len(atoms)} in the topology"
        ]
    for i, (a, b) in enumerate(zip(gro, atoms, strict=True), start=1):
        if a.name != b.name:
            return [
                f"{label}: atom {i} is {a.name} in the structure, "
                f"{b.name} in the topology"
            ]
    return []


def check_folder(folder: Path) -> tuple[list[str], list[str]]:
    """Problems and review notes of one molecule folder."""
    if not (folder / "meta.yml").is_file():
        return ["meta.yml is missing"], []
    meta = load_meta(folder)
    problems = []
    if not meta.get("name"):
        problems.append("meta.yml has no name")
    entries = meta.get("topologies") or []
    listed = {entry.get("file") for entry in entries}
    for path in sorted(folder.iterdir()):
        if path.suffix in TOPOLOGY_SUFFIXES and path.name not in listed:
            problems.append(f"{path.name}: not listed in meta.yml")
    reviews = []
    for entry in entries:
        found = check_entry(folder, entry)
        if entry.get("review"):
            reviews += [f"{entry['file']}: review: {entry['review']}", *found]
        else:
            problems += found
    return problems, reviews


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("root", nargs="?", default=".", type=Path)
    args = parser.parse_args(argv)
    root = args.root.resolve()

    failed = 0
    folders = molecule_dirs(root)
    for folder in folders:
        problems, reviews = check_folder(folder)
        for note in reviews:
            print(f"note  {folder.relative_to(root)}: {note}")
        for problem in problems:
            print(f"error {folder.relative_to(root)}: {problem}")
        failed += bool(problems)
    print(f"{len(folders) - failed} of {len(folders)} molecule folders ok")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
