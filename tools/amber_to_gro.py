"""Convert an AMBER topology (``NAME.prmtop`` + ``NAME.inpcrd``) to GROMACS.

Writes ``NAME.top`` and ``NAME.gro`` next to the input files.

Usage::

    python -m tools.amber_to_gro NAME
"""

import argparse

import parmed as pmd


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("name", help="path without extension, e.g. Surface/tms/tms")
    args = parser.parse_args(argv)

    amber = pmd.load_file(f"{args.name}.prmtop", f"{args.name}.inpcrd")
    amber.save(f"{args.name}.top")
    amber.save(f"{args.name}.gro")


if __name__ == "__main__":
    main()
