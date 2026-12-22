# Gemara ML Dataset Privacy Evaluation Report
- **Catalog:** `ML.PRIVACY` (Gemara `1.6.0`)
- **Dataset:** `sample_data/sanitized_train.csv` (4 rows)
- **Overall Verdict:** **PASS**

| Control ID | Requirement | Result | Details |
| :--- | :--- | :--- | :--- |
| `ML.PRIVACY.CTL01` | No Exposed Email Addresses | **PASS** | No unmasked emails found. |
| `ML.PRIVACY.CTL02` | No Exposed Phone Numbers | **PASS** | No unmasked phone numbers found. |
| `ML.PRIVACY.CTL03` | No Exposed Government or National ID Patterns | **PASS** | No 12-digit ID or IPv4 patterns found. |
| `ML.PRIVACY.CTL04` | Dataset Deduplication & Completeness | **PASS** | Dataset has zero duplicates and zero empty cells. |
