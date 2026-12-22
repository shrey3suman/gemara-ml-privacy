# Gemara ML Dataset Privacy Evaluation Report
- **Catalog:** `ML.PRIVACY` (Gemara `1.6.0`)
- **Dataset:** `sample_data/users_train.csv` (5 rows)
- **Overall Verdict:** **FAIL**

| Control ID | Requirement | Result | Details |
| :--- | :--- | :--- | :--- |
| `ML.PRIVACY.CTL01` | No Exposed Email Addresses | **FAIL** | Found 4 email match(es): row 2 (email), row 3 (email), row 5 (email) |
| `ML.PRIVACY.CTL02` | No Exposed Phone Numbers | **FAIL** | Found 4 phone match(es): row 2 (phone), row 3 (phone), row 4 (phone) |
| `ML.PRIVACY.CTL03` | No Exposed Government or National ID Patterns | **PASS** | No 12-digit ID or IPv4 patterns found. |
| `ML.PRIVACY.CTL04` | Dataset Deduplication & Completeness | **FAIL** | Found 1 duplicate row(s) and 2 empty cell(s). |
