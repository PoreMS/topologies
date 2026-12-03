"""Print the partial charges and the net charge of a GROMACS topology.

Usage::

    python -m tools.charge FILE.top
"""

import argparse

from tools.gromacs import read_topology


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file", help=".top or .itp file")
    args = parser.parse_args(argv)

    for molecule in read_topology(args.file).molecules:
        print(f"[ {molecule.name} ]")
        print([atom.charge for atom in molecule.atoms if atom.charge is not None])
        print(f"Molecule charge = {molecule.charge:.5f}")
        if molecule.placeholders:
            print(f"Not a number: {', '.join(molecule.placeholders)}")
        print()


if __name__ == "__main__":
    main()
