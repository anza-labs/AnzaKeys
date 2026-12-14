KICAD_CLI ?= kicad-cli
PYTHON ?= python3
OUT_DIR ?= _out

VARIANTS := Type-A Type-C
PCB_TARGETS := $(addprefix pcb-,$(VARIANTS))
SBOM_TARGETS := $(addprefix sbom-,$(VARIANTS))
GERBER_LAYERS := F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,F.Paste,B.Paste,Edge.Cuts
BOM_FIELDS := Reference,Value,Footprint,Datasheet,Description,Manufacturer,MPN

.PHONY: all pcbs sboms $(PCB_TARGETS) $(SBOM_TARGETS) erc

all: pcbs sboms

pcbs: $(PCB_TARGETS)

sboms: $(SBOM_TARGETS)

# Separate the plated holes and slots from the nonplated mounting holes.
$(PCB_TARGETS): DRILL_FLAGS := --excellon-separate-th

$(PCB_TARGETS): pcb-%:
	@set -eu; \
	dest="$(OUT_DIR)/$*/pcb"; \
	mkdir -p "$$dest"; \
	tmp=$$(mktemp -d "$$dest/.export.XXXXXX"); \
	trap 'rm -rf "$$tmp"' EXIT; \
	trap 'exit 1' HUP INT TERM; \
	$(KICAD_CLI) pcb export gerbers --layers "$(GERBER_LAYERS)" --output "$$tmp/" "$*/$*.kicad_pcb"; \
	$(KICAD_CLI) pcb export drill --format excellon --drill-origin absolute --excellon-units mm $(DRILL_FLAGS) \
		--output "$$tmp/" "$*/$*.kicad_pcb"; \
	$(PYTHON) -m zipfile -c "$$tmp/$*-gerbers.zip" "$$tmp"/*; \
	mv -f "$$tmp/$*-gerbers.zip" "$$dest/../"; \
	mv -f "$$tmp"/* "$$dest/"

$(SBOM_TARGETS): sbom-%:
	@set -eu; \
	dest="$(OUT_DIR)/$*"; \
	mkdir -p "$$dest"; \
	tmp=$$(mktemp -d "$$dest/.bom.XXXXXX"); \
	trap 'rm -rf "$$tmp"' EXIT; \
	trap 'exit 1' HUP INT TERM; \
	$(KICAD_CLI) sch export bom --exclude-dnp --fields "$(BOM_FIELDS)" --labels "$(BOM_FIELDS)" \
		--output "$$tmp/bom.csv" "$*/$*.kicad_sch"; \
	$(PYTHON) scripts/hardware_sbom.py "$*" "$$tmp/bom.csv" "$$tmp/sbom.cdx.json"; \
	$(PYTHON) -B scripts/parts_bom.py "$$tmp/bom.csv" Shared/parts.csv "$$tmp/parts-bom.csv"; \
	mv -f "$$tmp/bom.csv" "$$tmp/sbom.cdx.json" "$$tmp/parts-bom.csv" "$$dest/"

erc:
	for sch in **/*.kicad_sch; do echo $$sch; $(KICAD_CLI) sch erc $$sch ; done
