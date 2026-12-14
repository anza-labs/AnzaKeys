"""Convert a KiCad schematic BOM into a CycloneDX hardware BOM."""

import argparse
import csv
import json
from pathlib import Path


BOARD_FEATURES = (
    "AnzaKeys:Programming_EdgeFinger_",
    "AnzaKeys:TestPoint_Pad_",
    "AnzaKeys:USB_A_PCB_Edge_",
)


def build_sbom(variant, csv_path):
    with csv_path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        if not {"Reference", "Value", "Footprint"}.issubset(rows.fieldnames or []):
            raise ValueError(f"{csv_path}: missing required KiCad BOM columns")

        components = []
        references = set()
        for row in rows:
            reference = row["Reference"].strip()
            footprint = row["Footprint"].strip()
            if footprint.startswith(BOARD_FEATURES):
                continue
            if not reference or reference in references:
                raise ValueError(f"{csv_path}: missing or duplicate reference {reference!r}")
            references.add(reference)

            component = {
                "type": "device",
                "bom-ref": f"{variant}:{reference}",
                "name": row["Value"].strip() or reference,
                "properties": [
                    {"name": "kicad:reference", "value": reference},
                    {"name": "kicad:footprint", "value": footprint},
                ],
            }
            if row.get("Description"):
                component["description"] = row["Description"]
            if row.get("Manufacturer"):
                component["manufacturer"] = {"name": row["Manufacturer"]}
            if row.get("MPN"):
                component["properties"].append({"name": "kicad:mpn", "value": row["MPN"]})
            if row.get("Datasheet", "").startswith(("https://", "http://")):
                component["externalReferences"] = [
                    {"type": "documentation", "url": row["Datasheet"]}
                ]
            components.append(component)

    return {
        "$schema": "http://cyclonedx.org/schema/bom-1.6.schema.json",
        "bomFormat": "CycloneDX",
        "specVersion": "1.6",
        "version": 1,
        "metadata": {
            "component": {
                "type": "device",
                "bom-ref": variant,
                "name": f"AnzaKeys {variant}",
            }
        },
        "components": components,
        "dependencies": [
            {"ref": variant, "dependsOn": [part["bom-ref"] for part in components]}
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant")
    parser.add_argument("bom_csv", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sbom = build_sbom(args.variant, args.bom_csv)
    args.output.write_text(json.dumps(sbom, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
