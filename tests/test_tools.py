from pathlib import Path

import pytest
import yaml

from tools import catalog, check
from tools.gromacs import read_gro, read_topology

ROOT = Path(__file__).resolve().parents[1]

TOP = """\
; generated for a test
; second header line

[ atomtypes ]
; name  at.num  mass  charge  ptype  sigma  epsilon
 si  14  28.086  0.0  A  0.3  0.1
 os   8  16.000  0.0  A  0.3  0.7

[ moleculetype ]
; name  nrexcl
TMS  3

[ atoms ]
;  nr  type  resnr  res  atom  cgnr  charge  mass
    1  si    1  TMS  Si1  1  1.280000  28.086
    2  os    1  TMS  O1   2  -0.40     16.000
    3  os    1  TMS  O2   3   0.08     16.000  ; comment
"""

GRO = """\
test
    3
    1TMS    Si1    1   0.000   0.000   0.000
    1TMS     O1    2   0.000   0.000   0.150
    1TMS     O2    3   0.000   0.000   0.300
   1.0 1.0 1.0
"""


@pytest.fixture
def folder(tmp_path):
    (tmp_path / "tms.top").write_text(TOP)
    (tmp_path / "tms.gro").write_text(GRO)
    return tmp_path


def write_meta(folder, **entry):
    entry = {
        "file": "tms.top",
        "molecule": "TMS",
        "structure": "tms.gro",
        "charge": 0.96,
        **entry,
    }
    meta = {"name": "tms", "topologies": [entry]}
    (folder / "meta.yml").write_text(yaml.safe_dump(meta))


def test_read_topology(folder):
    top = read_topology(folder / "tms.top")
    assert top.header == ["generated for a test", "second header line"]
    assert list(top.atomtypes) == ["si", "os"]
    [mol] = top.molecules
    assert mol.name == "TMS"
    assert [a.name for a in mol.atoms] == ["Si1", "O1", "O2"]
    assert mol.placeholders == []
    assert mol.charge == pytest.approx(0.96)


def test_read_gro(folder):
    assert [(a.residue, a.name) for a in read_gro(folder / "tms.gro")] == [
        ("TMS", "Si1"),
        ("TMS", "O1"),
        ("TMS", "O2"),
    ]


def test_check_ok(folder):
    write_meta(folder)
    assert check.check_folder(folder) == ([], [])


def test_check_missing_meta(folder):
    assert check.check_folder(folder) == (["meta.yml is missing"], [])


def test_check_unlisted_topology(folder):
    write_meta(folder)
    (folder / "extra.itp").write_text(TOP)
    problems, _ = check.check_folder(folder)
    assert problems == ["extra.itp: not listed in meta.yml"]


def test_check_charge_changed(folder):
    write_meta(folder, charge=0.0)
    problems, _ = check.check_folder(folder)
    assert problems == ["tms.top: net charge of TMS is 0.96, meta.yml says 0.0"]


def test_check_free_molecule_needs_integer_charge(folder):
    text = (
        TOP.replace("1.280000", "0.0").replace(" si ", " c3 ").replace("  si ", "  c3 ")
    )
    (folder / "tms.top").write_text(text)
    write_meta(folder, charge=-0.32)
    problems, _ = check.check_folder(folder)
    assert problems == ["tms.top: free molecule TMS has net charge -0.32"]


def test_check_structure_mismatch(folder):
    (folder / "tms.gro").write_text(GRO.replace(" O2 ", " O3 "))
    write_meta(folder)
    problems, _ = check.check_folder(folder)
    assert problems == [
        "tms.gro vs tms.top: atom 3 is O3 in the structure, O2 in the topology"
    ]


def test_review_turns_problems_into_notes(folder):
    write_meta(folder, charge=0.0, review="charge to be checked")
    problems, notes = check.check_folder(folder)
    assert problems == []
    assert notes[0] == "tms.top: review: charge to be checked"


def test_unknown_license(folder):
    write_meta(folder, license="MIT")
    problems, _ = check.check_folder(folder)
    assert problems == ["tms.top: unknown license 'MIT'"]


def test_check_placeholder_is_an_error(folder):
    (folder / "tms.top").write_text(TOP.replace("1.280000", "CHARGESI"))
    write_meta(folder, charge=-0.32)
    problems, _ = check.check_folder(folder)
    assert problems == ["tms.top: charge of TMS is not a number: CHARGESI"]


def test_check_molecule_name(folder):
    write_meta(folder, molecule="TMSG")
    problems, _ = check.check_folder(folder)
    assert problems == ["tms.top: molecule is ['TMS'], meta.yml says TMSG"]


def test_check_bound_charge_needs_chargesi(folder):
    (folder / "tms.top").write_text(TOP.replace("0.08", "0.18"))
    write_meta(folder, charge=1.06)
    problems, _ = check.check_folder(folder)
    assert problems == [
        "tms.top: bound group TMS has net charge 1.06, not +0.96 or +0.64; "
        "mark it with chargesi: true"
    ]
    write_meta(folder, charge=1.06, chargesi=True)
    assert check.check_folder(folder) == ([], [])


def test_check_charged_bound_group(folder):
    (folder / "tms.top").write_text(TOP.replace("0.08", "1.08"))
    write_meta(folder, charge=1.96)
    assert check.check_folder(folder) == ([], [])


def test_check_chargesi_needs_silicon(folder):
    text = (
        TOP.replace("1.280000", "0.0").replace(" si ", " c3 ").replace("  si ", "  c3 ")
    )
    (folder / "tms.top").write_text(text)
    write_meta(folder, charge=-0.32, chargesi=True)
    problems, _ = check.check_folder(folder)
    assert "tms.top: chargesi is set, but no silicon is bound" in problems


def test_check_dihedral_phase(folder):
    dihedrals = """
[ dihedrals ]
    1  2  3  1  1  180.0000771  4.6  2
    2  1  3  2  4    0.0000000  4.6  2
    3  1  2  3  1  -15.5327930  4.6  2  ; phase from the structure
"""
    (folder / "tms.top").write_text(TOP + dihedrals)
    write_meta(folder)
    problems, _ = check.check_folder(folder)
    assert problems == [
        "tms.top: 1 dihedrals of TMS have a phase other than 0 or 180, "
        "the first 3-1-2-3"
    ]


def test_catalog_charge_text():
    assert catalog._charge({"charge": 2.0431}) == "2.0431"
    assert catalog._charge({"charge": 1.06, "chargesi": True}) == "1.06 †"
    assert catalog._charge({"charge": {"A": 1.0, "B": -1.0}}) == "A 1, B -1"


def test_repository_passes_check():
    assert check.main([str(ROOT)]) == 0


def test_readme_catalog_is_up_to_date():
    assert catalog.main([str(ROOT), "--check"]) == 0
