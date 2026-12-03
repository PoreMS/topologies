# topologies

[![CI](https://img.shields.io/github/actions/workflow/status/PoreMS/topologies/ci.yml?branch=main&label=CI)](https://github.com/PoreMS/topologies/actions/workflows/ci.yml)
[![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-lightgrey)](LICENSE)
[![Tools: GPLv3+](https://img.shields.io/badge/tools-GPLv3%2B-blue)](LICENSES/GPL-3.0-or-later.txt)

GROMACS topologies and structures of solvents, reactants, catalysts and
surface groups for molecular simulations of silica pores with
[PoreMS](https://github.com/PoreMS/PoreMS) and
[PoreSim](https://github.com/PoreMS/PoreSim).

- One folder per molecule, sorted by substance class (`Alcohol/`,
  `Surface/`, `Catalyst/`, ...), with the topology (`.top`/`.itp`), the
  structure (`.gro`) and, where they exist, the AMBER inputs (`.mol2`,
  `.frcmod`, `.pdb`) and the scripts or notebooks the topology was made with.
- A `meta.yml` in every folder records force field, origin, net charge and
  references of each topology; the [catalog](#catalog) below is generated
  from it.
- `tools/check.py` checks charges and structures in CI.

## Usage

Copy or link the files of a molecule into your simulation folder, or point
PoreSim to them. Each topology lists its force field in `meta.yml`; do not
mix topologies of different force fields in one system without checking the
combination rules and the `[ defaults ]` section.

In several GAFF topologies (e.g. the catalysts, `carboxyl_groups`,
`triisobutylaluminum`) the equilibrium bond lengths and angles come from DFT
calculations instead of GAFF; force constants and dihedrals are GAFF.

### Surface groups

Topologies of groups bound to the silica surface (`Surface/`, the anchored
catalysts and cyclodextrins) start with the surface silicon atom they are
bound to. It has the charge 1.28 of the silicon atoms in the PoreMS grid,
whose oxygen atoms have −0.64. Each grid oxygen is shared by two silicon
atoms, so a group is neutral together with its share of the grid:

| Binding | Grid oxygens | Net charge of the topology | Example |
|---|---|---|---|
| single | 3 | +0.96 (1.28 − 0.32) | `tms.top` |
| geminal | 2 | +0.64 (1.28 − 0.64, including the OH) | `tmsg.itp` |

Files ending in `g` (`tmsg.itp`, `c18g.itp`, ...) are the geminal variants
for a silicon atom with two binding sites. Older versions had the
placeholder `CHARGESI` instead of 1.28; `tools/check.py` reports any
charge that is not a number.

Some older groups do not fit this scheme (`dmdms`, `epoxi`, `epxproxi`,
`cata`, `catabm`, the cyclodextrins of Huq and the cyclodextrin tails).
PoreMS and PoreSim used to give the grid silicon and the anchor silicon the
same charge `CHARGESI`, chosen so that the whole system was neutral, and so
balanced the excess charge of these groups across the surface. They are
marked with `chargesi: true` in `meta.yml` and with † in the catalog. With
the fixed charge 1.28 such a system is not neutral: balance the charge
yourself, e.g. through the grid charges that PoreMS writes to `grid.itp`.
Charged catalysts have +1.96 (+0.96 plus the charge of the cation).

## Development

The tools need Python 3.12 or newer and [uv](https://docs.astral.sh/uv/):

```bash
uv sync                          # create .venv with pyyaml, pytest and ruff
uv run python -m tools.check     # check all molecule folders
uv run python -m tools.catalog   # regenerate the catalog in this README
uv run pytest                    # test the tools
uv run ruff check && uv run ruff format --check
```

`tools/amber_to_gro.py` and `tools/neutralize.py` need ParmEd:
`uv sync --group amber`.

### Adding a molecule

1. Create a folder below the matching substance class with a lowercase,
   ASCII-only name (no spaces or dots).
2. Add the topology, the structure and the files the topology was made from.
3. Add a `meta.yml`:

   ```yaml
   name: methanol
   publications:                 # optional: papers that used the molecule
     - https://doi.org/...
   topologies:
     - file: methanol.top
       molecule: MOL             # name in [ moleculetype ]
       structure: methanol.gro   # optional, checked atom by atom
       forcefield: GAFF
       source: AmberTools, converted with ParmEd   # optional
       charge: 0.0               # net charge, see python -m tools.charge
       chargesi: true            # only surface groups balanced with CHARGESI
       references:               # optional: force field or data source
         - https://doi.org/...
       license: Apache-2.0       # only if not CC-BY-4.0
       review: ...               # optional: known problem, shown with ⚠
   ```

4. Run `uv run python -m tools.check` and `uv run python -m tools.catalog`.

## Catalog

<!-- catalog:start -->

### Acid

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [formic_acid](Acid/formic_acid) | `formic_acid.top` | GAFF | 0 | [10.1021/acscatal.4c02626](https://doi.org/10.1021/acscatal.4c02626) |
|  | `formic_acid_gaff2.top` | GAFF2 | 0 | AmberTools |
|  | `formic_acid_schnabel_virtual.top` | Schnabel et al. (2007), GAFF2 force constants | 0 | Schnabel et al., Chem. Phys. Lett. 435 (2007) 268 |

### Alcohol

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [1-butanol](Alcohol/1-butanol) | `1-butanol.top` | GAFF | 0 | FreeSolv mobley_1019269, converted with acpype ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x), [10.1021/acs.jpcc.3c01974](https://doi.org/10.1021/acs.jpcc.3c01974)) |
|  | `1-butanol_DC.top` | GAFF-DC | 0 | FreeSolv mobley_1019269, charges from Hydroxynator ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x)) |
| [1-heptanol](Alcohol/1-heptanol) | `1-heptanol.top` | GAFF | 0 | FreeSolv mobley_5079234, converted with acpype ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x)) |
|  | `1-heptanol_DC.top` | GAFF-DC | 0 | FreeSolv mobley_5079234, charges from Hydroxynator ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x)) |
| [1-pentanol](Alcohol/1-pentanol) | `1-pentanol.top` | GAFF | 0 | FreeSolv mobley_5759258, converted with acpype ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x)) |
|  | `1-pentanol_DC.top` | GAFF-DC | 0 | FreeSolv mobley_5759258, charges from Hydroxynator ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x)) |
| [1-propanol](Alcohol/1-propanol) | `1-propanol.top` | GAFF | 0 | FreeSolv mobley_313406, converted with acpype ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x), [10.1021/acs.jpcc.3c01974](https://doi.org/10.1021/acs.jpcc.3c01974)) |
|  | `1-propanol_DC.top` | GAFF-DC | 0 | FreeSolv mobley_313406, charges from Hydroxynator ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x)) |
| [ethanol](Alcohol/ethanol) | `ethanol.top` | GAFF | 0 | FreeSolv mobley_2310185, converted with acpype ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x), [10.1021/acs.jpcc.3c01974](https://doi.org/10.1021/acs.jpcc.3c01974)) |
|  | `ethanol_DC.top` | GAFF-DC | 0 | FreeSolv mobley_2310185, charges from Hydroxynator ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x)) |
| [glycerol](Alcohol/glycerol) | `glycerol.top` | GAFF | 0 | FreeSolv mobley_3259411, converted with acpype ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x)) |
|  | `glycerol_DC.top` | GAFF-DC | 0 | FreeSolv mobley_3259411, charges from Hydroxynator ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x)) |
| [methanol](Alcohol/methanol) | `methanol.top` | GAFF | 0 | FreeSolv mobley_1636752, converted with acpype ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x), [10.1021/acs.jpcc.3c01974](https://doi.org/10.1021/acs.jpcc.3c01974), [10.1021/acscatal.6c01499](https://doi.org/10.1021/acscatal.6c01499)) |
|  | `methanol_DC.top` | GAFF-DC | 0 | FreeSolv mobley_1636752, charges from Hydroxynator ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x)) |

### Alkane

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [cyclohexane](Alkane/cyclohexane) | `cyclohexane.top` | Nikitin et al. (2014) | 0 | [10.1007/s00894-014-2143-6](https://doi.org/10.1007/s00894-014-2143-6), [10.1021/acs.jpcc.3c01974](https://doi.org/10.1021/acs.jpcc.3c01974) |
| [cyclopentane](Alkane/cyclopentane) | `cyclopentane.top` | Nikitin et al. (2014) | 0 | [10.1007/s00894-014-2143-6](https://doi.org/10.1007/s00894-014-2143-6), [10.1021/acs.jpcc.3c01974](https://doi.org/10.1021/acs.jpcc.3c01974) |
| [heptane](Alkane/heptane) | `heptane.top` | Nikitin et al. (2014) | 0 | [10.1007/s00894-014-2143-6](https://doi.org/10.1007/s00894-014-2143-6), [10.1021/acs.jpcc.3c01974](https://doi.org/10.1021/acs.jpcc.3c01974) |
| [hexadecane](Alkane/hexadecane) | `hexadecane.top` | Nikitin et al. (2014) | 0 | [10.1007/s00894-014-2143-6](https://doi.org/10.1007/s00894-014-2143-6) |
| [hexane](Alkane/hexane) | `hexane.top` | Nikitin et al. (2014) | 0 | [10.1007/s00894-014-2143-6](https://doi.org/10.1007/s00894-014-2143-6), [10.1021/acs.jpcc.3c01974](https://doi.org/10.1021/acs.jpcc.3c01974) |

### Alkene

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [1_alkenes/c12](Alkene/1_alkenes/c12) | `c12.top` | GAFF | 0 | AmberTools, converted with ParmEd ([10.1039/d5cy01483b](https://doi.org/10.1039/d5cy01483b)) |
| [1_alkenes/c14](Alkene/1_alkenes/c14) | `c14.top` | GAFF | 0 | AmberTools, converted with ParmEd ([10.1039/d5cy01483b](https://doi.org/10.1039/d5cy01483b)) |
| [1_alkenes/c16](Alkene/1_alkenes/c16) | `c16.top` | GAFF | 0 | AmberTools, converted with ParmEd ([10.1039/d5cy01483b](https://doi.org/10.1039/d5cy01483b)) |
| [1_alkenes/c18](Alkene/1_alkenes/c18) | `c18.top` | GAFF | 0 | AmberTools, converted with ParmEd ([10.1039/d5cy01483b](https://doi.org/10.1039/d5cy01483b)) |
| [cyclooctene](Alkene/cyclooctene) | `cyclooctene.top` | GAFF | 0 | AmberTools, converted with ParmEd ([10.1021/jacs.4c18171](https://doi.org/10.1021/jacs.4c18171)) |
| [ethene](Alkene/ethene) | `ethene.top` | GAFF | 0 |  |

### Aromatic

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [benzene](Aromatic/benzene) | `benzene.top` | GAFF | 0 | FreeSolv mobley_3053621, converted with acpype ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x), [10.1021/acs.jpcc.3c01974](https://doi.org/10.1021/acs.jpcc.3c01974), [10.1021/jacs.4c18171](https://doi.org/10.1021/jacs.4c18171), [10.1021/acs.organomet.6c00033](https://doi.org/10.1021/acs.organomet.6c00033), [10.1007/s10450-022-00356-w](https://doi.org/10.1007/s10450-022-00356-w)) |
| [mesitylene](Aromatic/mesitylene) | `TMB.top` | GAFF | 0 | AmberTools, converted with ParmEd ([10.1021/acscatal.6c01499](https://doi.org/10.1021/acscatal.6c01499)) |
| [naphthalene](Aromatic/naphthalene) | `naphthalene.top` | GAFF | 0 | FreeSolv mobley_282648, converted with acpype ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x)) |
| [nitrophenol](Aromatic/nitrophenol) | `nitrophenol.top` | GAFF | 0 | FreeSolv mobley_2751110, converted with acpype ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x), [10.1007/s10450-022-00356-w](https://doi.org/10.1007/s10450-022-00356-w)) |
| [pyridine](Aromatic/pyridine) | `pyridine.top` | GAFF | 0 | FreeSolv mobley_296847, converted with acpype ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x), [10.1021/acs.jpcc.3c01974](https://doi.org/10.1021/acs.jpcc.3c01974)) |
| [pyrrole](Aromatic/pyrrole) | `pyrrole.top` | GAFF | 0 | FreeSolv mobley_2837389, converted with acpype ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x), [10.1021/acs.jpcc.3c01974](https://doi.org/10.1021/acs.jpcc.3c01974)) |
|  | `pyrrole_gaff2.top` | GAFF2 | 0 | AmberTools |
| [toluene](Aromatic/toluene) | `toluene.top` | GAFF | 0 | FreeSolv mobley_1873346, converted with acpype ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x), [10.1021/acs.jpcc.3c01974](https://doi.org/10.1021/acs.jpcc.3c01974), [10.1039/d5cy01483b](https://doi.org/10.1039/d5cy01483b)) |

### Catalyst

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [cata](Catalyst/cata) | `cata.top` | GAFF | 1.0307 † |  |
|  | `catag.itp` | GAFF | 0.7107 † |  |
| [catabm](Catalyst/catabm) | `catabm.top` | GAFF | 1.0682 † |  |
|  | `catabmg.itp` | GAFF | 0.7482 † |  |
| [cu-catalyst/cat](Catalyst/cu-catalyst/cat) | `cat.top` | GAFF | 1 | AmberTools, converted with ParmEd ([10.1021/acscatal.6c01499](https://doi.org/10.1021/acscatal.6c01499)) |
| [cu-catalyst/cat_pore](Catalyst/cu-catalyst/cat_pore) | `cat_pore.top` | GAFF | 1.96 | AmberTools, converted with ParmEd ([10.1021/acscatal.6c01499](https://doi.org/10.1021/acscatal.6c01499)) |
| [molybdenum3](Catalyst/molybdenum3) | `mo3_anion.top` | GAFF | -1 | [10.1021/jacs.4c18171](https://doi.org/10.1021/jacs.4c18171) |
|  | `mo3_kation.top` | GAFF | 1.96 |  |
|  | `mo3_kation_temp.top` | GAFF | 1.96 |  |

### Cyclodextrin

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [alpha/grid_huq](Cyclodextrin/alpha/grid_huq) | `acd.top` | GAFF | -0.04 † |  |
| [alpha/grid_trofymchuk](Cyclodextrin/alpha/grid_trofymchuk) | `acd.top` | GAFF | 0.96 |  |
| [alpha/native](Cyclodextrin/alpha/native) | `acd.itp` | GLYCAM06 | 0 | [10.1002/jcc.20820](https://doi.org/10.1002/jcc.20820) |
| [beta/grid_huq](Cyclodextrin/beta/grid_huq) | `bcd.top` | GAFF | -0.04 † |  |
| [beta/grid_trofymchuk](Cyclodextrin/beta/grid_trofymchuk) | `bcd.top` | GAFF | 0.96 |  |
| [beta/native](Cyclodextrin/beta/native) | `bcd.itp` | GLYCAM06 | 0 | [10.1002/jcc.20820](https://doi.org/10.1002/jcc.20820) |
| [gamma/grid_huq](Cyclodextrin/gamma/grid_huq) | `gcd.top` | GAFF | -0.04 † |  |
| [gamma/grid_trofymchuk](Cyclodextrin/gamma/grid_trofymchuk) | `gcd.top` | GAFF | 0.96 |  |
| [gamma/native](Cyclodextrin/gamma/native) | `gcd.itp` | GLYCAM06 | 0 | [10.1002/jcc.20820](https://doi.org/10.1002/jcc.20820) |
| [grid/huq/connect](Cyclodextrin/grid/huq/connect) | `cydtail.top` | GAFF | 0 |  |
|  | `cydtail_new.top` ⚠ | GAFF | -0.9295 |  |
| [grid/huq/connect_tail](Cyclodextrin/grid/huq/connect_tail) | `cydtail.top` | GAFF | 0 | AmberTools, converted with ParmEd |
| [grid/huq/tail](Cyclodextrin/grid/huq/tail) | `cydtail.top` | GAFF | 0.8158 † |  |
|  | `cydtail_new.top` | GAFF | 1.3881 † |  |
| [grid/trofymchuk/connect_tail](Cyclodextrin/grid/trofymchuk/connect_tail) | `cydtail.top` ⚠ | GAFF | 1.3741 † |  |

### Ester

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [beta_keto_ester](Ester/beta_keto_ester) | `BKE.top` | GAFF | 0 | AmberTools, converted with ParmEd ([10.1021/acscatal.6c01499](https://doi.org/10.1021/acscatal.6c01499)) |
| [ethyl_iminoester](Ester/ethyl_iminoester) | `EIE.top` | GAFF | 0 | AmberTools, converted with ParmEd |
| [product4](Ester/product4) | `product4.top` | GAFF | 0 |  |
| [product5](Ester/product5) | `product5.top` | GAFF | 0 |  |
| [product5_dim](Ester/product5_dim) | `product5_dim.top` | GAFF | 0 |  |
| [substrate4](Ester/substrate4) | `substrate4.top` | GAFF | 0 |  |
| [substrate5](Ester/substrate5) | `substrate5.top` | GAFF | 0 |  |

### Ether

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [mtbe](Ether/mtbe) | `MTBE.itp` | OPLS-AA | 0 | LigParGen ([10.1093/nar/gkx312](https://doi.org/10.1093/nar/gkx312)) |

### Heterocycle

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [dioxane](Heterocycle/dioxane) | `dioxane.top` | GAFF | 0 | FreeSolv mobley_6739648, converted with acpype ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x), [10.1021/acscatal.4c02626](https://doi.org/10.1021/acscatal.4c02626)) |
|  | `dioxane_gaff2.top` | GAFF2 | 0 | AmberTools |
|  | `dioxane_oplsaa_ligpargen.top` | OPLS-AA | 0 | M3-Small-Molecules, models/AA/oplsaa-LigParGen/DIOX_LigParGen.itp ([10.1093/nar/gkx312](https://doi.org/10.1093/nar/gkx312)) — license: Apache-2.0 |
| [tetrahydrofuran](Heterocycle/tetrahydrofuran) | `tetrahydrofuran.top` | GAFF | 0 | FreeSolv mobley_8882696, converted with acpype ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x), [10.1021/acs.jpcc.3c01974](https://doi.org/10.1021/acs.jpcc.3c01974)) |
|  | `tetrahydrofuran_gaff2.top` | GAFF2 | 0 | AmberTools |

### Imide

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [maleimide](Imide/maleimide) | `NMM.top` | GAFF | 0 | AmberTools, converted with ParmEd ([10.1021/acscatal.6c01499](https://doi.org/10.1021/acscatal.6c01499)) |

### Ion

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [chloride](Ion/chloride) | `chloride.top` | ? | -1 |  |
| [sodium](Ion/sodium) | `sodium.top` | ? | 1 | built by hand |

### Misc

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [acetonitrile](Misc/acetonitrile) | `acetonitrile.top` | GAFF | 0 | FreeSolv mobley_7532833, converted with acpype ([10.1007/s10822-014-9747-x](https://doi.org/10.1007/s10822-014-9747-x)) |
|  | `acetonitrile_gaff2.top` | GAFF2 | 0 | AmberTools |
|  | `acetonitrile_marburg.itp` | CGenFF | 0 | Fischer, van Maaren, Ditz, van der Spoel (2015) — license: third-party |
|  | `acetonitrile_trappe-eh.top` | TraPPE-EH | 0 | [10.1021/jp0504827](https://doi.org/10.1021/jp0504827) |
|  | `acetonitrile_trappe-ua.top` | TraPPE-UA | 0 | [10.1021/jp0504827](https://doi.org/10.1021/jp0504827) |
| [oxygen](Misc/oxygen) | `oxygen.top` | ? | 0 | built by hand |

### Polymers

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [cyclooctene](Polymers/cyclooctene) | `10_mer_cyclooctene.top` | GAFF | 0 | AmberTools, converted with ParmEd ([10.1021/jacs.4c18171](https://doi.org/10.1021/jacs.4c18171)) |
|  | `5_mer_cyclooctene.top` | GAFF | 0 | AmberTools, converted with ParmEd |
|  | `8_mer_cyclooctene.top` | GAFF | 0 | AmberTools, converted with ParmEd |

### Products

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [1_4_diene](Products/1_4_diene) | `product.top` | GAFF | 0 | AmberTools, converted with ParmEd ([10.1021/acs.organomet.6c00033](https://doi.org/10.1021/acs.organomet.6c00033)) |
| [cyclic_beta_ketoester](Products/cyclic_beta_ketoester) | `PRR.top` | GAFF | 0 | AmberTools, converted with ParmEd ([10.1021/acscatal.6c01499](https://doi.org/10.1021/acscatal.6c01499)) |

### Substrates

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [1_6_enyne](Substrates/1_6_enyne) | `substrate.top` | GAFF | 0 | AmberTools, converted with ParmEd ([10.1021/acs.organomet.6c00033](https://doi.org/10.1021/acs.organomet.6c00033)) |

### Surface

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [c18](Surface/c18) | `c18.top` | GAFF | 0.96 |  |
|  | `c18g.itp` | GAFF | 0.64 |  |
| [carboxyl_groups/c2ccooh](Surface/carboxyl_groups/c2ccooh) | `PCS.top` | GAFF | 0.96 | AmberTools, converted with ParmEd ([10.1021/acs.organomet.6c00033](https://doi.org/10.1021/acs.organomet.6c00033)) |
|  | `PCSG.top` | GAFF | 0.64 | AmberTools, converted with ParmEd |
| [carboxyl_groups/ccooh](Surface/carboxyl_groups/ccooh) | `ACS.top` | GAFF | 0.96 | AmberTools, converted with ParmEd ([10.1021/acs.organomet.6c00033](https://doi.org/10.1021/acs.organomet.6c00033)) |
|  | `ACSG.top` | GAFF | 0.64 | AmberTools, converted with ParmEd |
| [dmdms](Surface/dmdms) | `dmdms.top` | GAFF | 1.06 † |  |
|  | `dmdmsg.itp` | GAFF | 0.74 † |  |
| [epoxi](Surface/epoxi) | `epoxi.top` | GAFF | 1.083 † |  |
|  | `epoxig.itp` | GAFF | 0.763 † |  |
| [epxproxi](Surface/epxproxi) | `epxproxi.top` | GAFF | 2.0431 † |  |
| [propylamine](Surface/propylamine) | `propylamine.top` | GAFF | 0.96 |  |
|  | `propylamineg.itp` | GAFF | 0.64 |  |
| [tms](Surface/tms) | `TMS.top` | GAFF | 0.96 |  |
|  | `TMSG.top` | GAFF | 0.64 |  |
| [triisobutylaluminum](Surface/triisobutylaluminum) | `triisobutylaluminum.top` | GAFF | 0.96 | AmberTools, converted with ParmEd |

### Water

| Folder | Topology | Force field | Net charge | Source |
|---|---|---|---|---|
| [Water](Water) | `tip3p.top` | TIP3P | 0 | [10.1063/1.445869](https://doi.org/10.1063/1.445869), [10.1021/acs.jpcc.3c01974](https://doi.org/10.1021/acs.jpcc.3c01974) |
|  | `tip4p2005.top` | TIP4P/2005 | 0 | [10.1063/1.2121687](https://doi.org/10.1063/1.2121687) |

† Net charge does not fit the surface scheme; it was balanced with `CHARGESI` before (see [Surface groups](#surface-groups)).

### Open questions (⚠)

- `Cyclodextrin/grid/huq/connect/cydtail_new.top`: net charge -0.9295 without a silicon anchor, while cydtail.top in the same folder is neutral
- `Cyclodextrin/grid/trofymchuk/connect_tail/cydtail.top`: the topology has 40 atoms, cydtail.gro only 37

<!-- catalog:end -->

## License

The topologies, structures and other data are licensed under the
[Creative Commons Attribution 4.0 International](LICENSE) license (CC BY 4.0):
you may use, share and adapt them if you give appropriate credit, see
[Citation](#citation). The Python code in `tools/` and `tests/` is licensed
under the [GNU General Public License v3.0 or later](LICENSES/GPL-3.0-or-later.txt).

The topologies were generated with third-party software such as
AmberTools (antechamber, parmchk2, tleap), acpype, ParmEd, LigParGen and
Hydroxynator. Their licenses cover the programs, not the files generated
with them. The force field parameters come from the publications listed in
the catalog (GAFF, GAFF2, OPLS-AA, TraPPE, GLYCAM06, ...); please cite them
together with this collection. Exceptions:

- Files from [FreeSolv](https://github.com/MobleyLab/FreeSolv) (`mobley_*`
  in the header) are licensed under CC BY 4.0 by the Mobley Lab and cite
  Mobley and Guthrie (2014).
- `Heterocycle/dioxane/dioxane_oplsaa_ligpargen.top` is taken from
  [M3-Small-Molecules](https://github.com/Martini-Force-Field-Initiative/M3-Small-Molecules)
  and licensed under the [Apache License 2.0](LICENSES/Apache-2.0.txt).
- Files marked `license: third-party` in `meta.yml`
  (`Misc/acetonitrile/acetonitrile_marburg.itp`) are distributed under the
  terms of their original source.

## Citation

If you use these topologies, please cite this repository (see
[CITATION.cff](CITATION.cff)) and the force field references given in the
catalog.
