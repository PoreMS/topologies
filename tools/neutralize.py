"""Round the partial charges of ``NAME.mol2`` so that they sum to an integer.

The file is overwritten.

Usage::

    python -m tools.neutralize NAME [--precision 6]
"""

import argparse

import parmed as pmd


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("name", help="path without extension, e.g. Surface/tms/tms")
    parser.add_argument("--precision", type=int, default=6, help="decimal places")
    args = parser.parse_args(argv)

    residue = pmd.load_file(f"{args.name}.mol2")
    residue.fix_charges(precision=args.precision)
    residue.save(f"{args.name}.mol2")


if __name__ == "__main__":
    main()
