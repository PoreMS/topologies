"""Minimal readers for GROMACS topology (``.top``/``.itp``) and ``.gro`` files.

Only what the checks need is parsed: the molecule types with their atoms,
the atom types, and the atoms of a structure file. Preprocessor directives
(``#include``, ``#ifdef``) are not evaluated.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

_SECTION = re.compile(r"^\[\s*(\w+)\s*\]")


@dataclass
class Atom:
    """One entry of an ``[ atoms ]`` section."""

    type: str
    residue: str
    name: str
    charge: float | None
    #: text found instead of a number in the charge column
    placeholder: str | None = None


@dataclass
class MoleculeType:
    """One ``[ moleculetype ]`` with its atoms and dihedrals."""

    name: str
    atoms: list[Atom] = field(default_factory=list)
    #: fields of the ``[ dihedrals ]`` lines, without comments
    dihedrals: list[list[str]] = field(default_factory=list)

    @property
    def charge(self) -> float:
        """Sum of the numeric charges."""
        return sum(atom.charge for atom in self.atoms if atom.charge is not None)

    @property
    def placeholders(self) -> list[str]:
        """Texts found instead of a numeric charge, in atom order."""
        return [atom.placeholder for atom in self.atoms if atom.placeholder]


@dataclass
class Topology:
    """Content of a ``.top`` or ``.itp`` file."""

    path: Path
    header: list[str]
    atomtypes: dict[str, list[str]]
    molecules: list[MoleculeType]


def _strip_comment(line: str) -> str:
    return line.split(";", 1)[0].strip()


def read_topology(path: str | Path) -> Topology:
    """Read the header comments, atom types and molecule types of a topology."""
    path = Path(path)
    header: list[str] = []
    atomtypes: dict[str, list[str]] = {}
    molecules: list[MoleculeType] = []
    section = None
    in_header = True

    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.strip()
        if in_header:
            if line.startswith(";"):
                text = line.lstrip(";").strip()
                if text:
                    header.append(text)
                continue
            if line:
                in_header = False

        content = _strip_comment(line)
        if not content:
            continue
        match = _SECTION.match(content)
        if match:
            section = match.group(1).lower()
            continue
        if content.startswith("#"):
            continue

        fields = content.split()
        if section == "atomtypes":
            atomtypes[fields[0]] = fields[1:]
        elif section == "moleculetype":
            molecules.append(MoleculeType(fields[0]))
        elif section == "atoms" and molecules and len(fields) >= 5:
            charge: float | None = None
            placeholder = None
            if len(fields) >= 7:
                try:
                    charge = float(fields[6])
                except ValueError:
                    placeholder = fields[6]
            else:
                charge = 0.0
            molecules[-1].atoms.append(
                Atom(fields[1], fields[3], fields[4], charge, placeholder)
            )
        elif section == "dihedrals" and molecules:
            molecules[-1].dihedrals.append(fields)

    return Topology(path, header, atomtypes, molecules)


@dataclass
class GroAtom:
    """One atom line of a ``.gro`` file."""

    residue: str
    name: str


def read_gro(path: str | Path) -> list[GroAtom]:
    """Read the residue and atom names of a ``.gro`` file."""
    lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    num = int(lines[1].split()[0])
    return [
        GroAtom(line[5:10].strip(), line[10:15].strip()) for line in lines[2 : 2 + num]
    ]
