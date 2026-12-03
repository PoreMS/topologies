"""Write the molecule catalog of the README from the ``meta.yml`` files.

The catalog replaces everything between the ``catalog:start`` and
``catalog:end`` markers of ``README.md``.

Usage::

    python -m tools.catalog          # update README.md
    python -m tools.catalog --check  # fail if README.md is out of date
"""

from __future__ import annotations

import argparse
import sys
from itertools import groupby
from pathlib import Path

from tools.check import load_meta, molecule_dirs

#: footnote for topologies whose charge was balanced with CHARGESI
CHARGESI_MARK = "†"
CHARGESI_NOTE = (
    f"{CHARGESI_MARK} Net charge does not fit the surface scheme; it was balanced "
    "with `CHARGESI` before (see [Surface groups](#surface-groups))."
)

START = "<!-- catalog:start -->"
END = "<!-- catalog:end -->"


def _charge(entry: dict) -> str:
    charge = entry.get("charge")
    if isinstance(charge, dict):
        text = ", ".join(f"{mol} {value:g}" for mol, value in charge.items())
    else:
        text = f"{charge:g}" if charge is not None else "?"
    if entry.get("chargesi"):
        text += f" {CHARGESI_MARK}"
    return text


def _doi_links(urls: list[str]) -> str:
    return ", ".join(f"[{url.removeprefix('https://doi.org/')}]({url})" for url in urls)


def render(root: Path) -> str:
    """Markdown catalog of all molecule folders below ``root``."""
    folders = [folder.relative_to(root) for folder in molecule_dirs(root)]
    lines = []
    reviews = []
    chargesi = False
    for category, group in groupby(folders, key=lambda folder: folder.parts[0]):
        lines += [
            f"### {category}",
            "",
            "| Folder | Topology | Force field | Net charge | Source |",
            "|---|---|---|---|---|",
        ]
        for folder in group:
            meta = load_meta(root / folder)
            label = "/".join(folder.parts[1:]) or folder.parts[0]
            link = f"[{label}]({folder.as_posix()})"
            for i, entry in enumerate(meta.get("topologies") or []):
                source = entry.get("source", "")
                refs = entry.get("references") or []
                if i == 0 and meta.get("publications"):
                    refs = [*refs, *meta["publications"]]
                if refs:
                    source = (
                        f"{source} ({_doi_links(refs)})" if source else _doi_links(refs)
                    )
                if entry.get("license"):
                    source += f" — license: {entry['license']}"
                name = f"`{entry['file']}`"
                if entry.get("review"):
                    name += " ⚠"
                    reviews.append(
                        f"- `{folder.as_posix()}/{entry['file']}`: {entry['review']}"
                    )
                chargesi = chargesi or bool(entry.get("chargesi"))
                forcefield = entry.get("forcefield") or "?"
                lines.append(
                    f"| {link if i == 0 else ''} | {name} | {forcefield} "
                    f"| {_charge(entry)} | {source} |"
                )
        lines.append("")
    if chargesi:
        lines += [CHARGESI_NOTE, ""]
    if reviews:
        lines += ["### Open questions (⚠)", "", *reviews, ""]
    return "\n".join(lines).rstrip() + "\n"


def update(readme: Path, catalog: str) -> str:
    text = readme.read_text(encoding="utf-8")
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    return f"{head}{START}\n\n{catalog}\n{END}{tail}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("root", nargs="?", default=".", type=Path)
    parser.add_argument("--check", action="store_true", help="only check README.md")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    readme = root / "README.md"
    new = update(readme, render(root))
    if args.check:
        if new != readme.read_text(encoding="utf-8"):
            print("README.md is out of date, run: python -m tools.catalog")
            return 1
        return 0
    readme.write_text(new, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
