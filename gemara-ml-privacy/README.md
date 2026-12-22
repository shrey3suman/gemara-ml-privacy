# Gemara ML Dataset Privacy & Quality Inspector

A lightweight, zero-dependency compliance checker that pairs an **OpenSSF Gemara (`v1.6.0`) Layer 2 Control Catalog** (`catalog/ml-privacy-controls.yaml`) with a **Python evaluation script** (`inspector.py`) to catch exposed PII, duplicate rows, and missing cells in ML training datasets (`.csv`) before model training.

## Controls Checked (`ML.PRIVACY`)
- **`ML.PRIVACY.CTL01` — No Exposed Email Addresses:** Flags unmasked email patterns across all columns.
- **`ML.PRIVACY.CTL02` — No Exposed Phone Numbers:** Flags unmasked mobile/telephone numbers (including `+91` and 10-digit formats).
- **`ML.PRIVACY.CTL03` — No Exposed Government or National ID Patterns:** Flags 12-digit national ID patterns and raw IPv4 addresses.
- **`ML.PRIVACY.CTL04` — Dataset Deduplication & Completeness:** Flags exact duplicate rows and empty cells.

## Quick Start

1. **Validate the Gemara Control Catalog (`cue vet`):**
   ```bash
   cue vet -d '#ControlCatalog' <path-to-gemara-v1.6.0-cue-files> catalog/ml-privacy-controls.yaml
   ```

2. **Scan a dirty dataset (`FAIL` example):**
   ```bash
   python3 inspector.py sample_data/users_train.csv
   cat results/report.md
   ```

3. **Scan a sanitized dataset (`PASS` example):**
   ```bash
   python3 inspector.py sample_data/users_clean.csv --json-out results/clean-eval.json --md-out results/clean-report.md
   cat results/clean-report.md
   ```

## Repository Structure
- `catalog/ml-privacy-controls.yaml` — Gemara `v1.6.0` Layer 2 Control Catalog.
- `inspector.py` — Standard-library Python evaluator outputting JSON and Markdown evaluation reports.
- `sample_data/` — Sample dirty (`users_train.csv`) and clean (`users_clean.csv`) datasets.
- `results/` — Generated compliance evaluation logs and Markdown reports.

