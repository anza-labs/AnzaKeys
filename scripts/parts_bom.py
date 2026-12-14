"""Group a KiCad schematic BOM into purchasing lines."""

import argparse
import csv
from pathlib import Path

from hardware_sbom import BOARD_FEATURES


FIELDS = ("Part Number", "LCSC Part Number", "Quantity", "Manufacturer", "References",
          "Value", "Footprint", "Status", "Notes")


def build_parts_bom(bom_path, catalog_path):
    with catalog_path.open(encoding="utf-8-sig", newline="") as stream:
        catalog = {}
        for row in csv.DictReader(stream):
            key = row["Value"], row["Footprint"]
            if key in catalog:
                raise ValueError(f"{catalog_path}: duplicate selection for {key}")
            catalog[key] = row

    with bom_path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        if not {"Reference", "Value", "Footprint"}.issubset(rows.fieldnames or []):
            raise ValueError(f"{bom_path}: missing required KiCad BOM columns")

        grouped = {}
        references = set()
        for row in rows:
            footprint = row["Footprint"].strip()
            if footprint.startswith(BOARD_FEATURES):
                continue
            reference = row["Reference"].strip()
            if not reference or reference in references:
                raise ValueError(f"{bom_path}: missing or duplicate reference {reference!r}")
            references.add(reference)

            value = row["Value"].strip()
            selection = catalog.get((value, footprint), {})
            specified = (row.get("MPN") or "").strip()
            part = specified or selection.get("Part Number") or "TBD"
            manufacturer = (row.get("Manufacturer") or "").strip()
            if not specified or specified == selection.get("Part Number"):
                manufacturer = manufacturer or selection.get("Manufacturer", "")
            status = "Design-specified" if specified else selection.get("Status", "Unselected")
            matches_catalog = part == selection.get("Part Number")
            lcsc = selection.get("LCSC Part Number", "") if matches_catalog else ""
            notes = selection.get("Notes", "") if matches_catalog else ""
            key = (part, lcsc, manufacturer, value, footprint, status, notes)
            grouped.setdefault(key, []).append(reference)

    for (part, lcsc, manufacturer, value, footprint, status, notes), refs in grouped.items():
        yield (part, lcsc, len(refs), manufacturer, ", ".join(refs), value, footprint, status, notes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bom_csv", type=Path)
    parser.add_argument("catalog", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = list(build_parts_bom(args.bom_csv, args.catalog))
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(FIELDS)
        writer.writerows(rows)


if __name__ == "__main__":
    main()
