import argparse
import csv
import json
import re
from datetime import datetime, timezone
from pathlib import Path

EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
PHONE_RE = re.compile(r"(?:\+91[\-\s]?)?[6-9]\d{9}\b")
ID_OR_IP_RE = re.compile(r"(?:\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b|\b(?:\d{1,3}\.){3}\d{1,3}\b)")

def evaluate_dataset(csv_path: Path) -> dict:
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        rows = list(reader)

    email_hits, phone_hits, id_ip_hits = [], [], []
    seen_rows = set()
    duplicate_count = 0
    missing_count = 0

    for idx, row in enumerate(rows, start=2):
        row_tuple = tuple(row.get(h, "") for h in headers)
        if row_tuple in seen_rows:
            duplicate_count += 1
        else:
            seen_rows.add(row_tuple)

        for col, val in row.items():
            text = (val or "").strip()
            if not text:
                missing_count += 1
                continue
            if EMAIL_RE.search(text):
                email_hits.append(f"row {idx} ({col})")
            if PHONE_RE.search(text):
                phone_hits.append(f"row {idx} ({col})")
            if ID_OR_IP_RE.search(text):
                id_ip_hits.append(f"row {idx} ({col})")

    evaluations = [
        {
            "control-id": "ML.PRIVACY.CTL01",
            "requirement-id": "ML.PRIVACY.CTL01.AR01",
            "title": "No Exposed Email Addresses",
            "result": "PASS" if not email_hits else "FAIL",
            "message": "No unmasked emails found." if not email_hits else f"Found {len(email_hits)} email match(es): {', '.join(email_hits[:3])}",
        },
        {
            "control-id": "ML.PRIVACY.CTL02",
            "requirement-id": "ML.PRIVACY.CTL02.AR01",
            "title": "No Exposed Phone Numbers",
            "result": "PASS" if not phone_hits else "FAIL",
            "message": "No unmasked phone numbers found." if not phone_hits else f"Found {len(phone_hits)} phone match(es): {', '.join(phone_hits[:3])}",
        },
        {
            "control-id": "ML.PRIVACY.CTL03",
            "requirement-id": "ML.PRIVACY.CTL03.AR01",
            "title": "No Exposed Government or National ID Patterns",
            "result": "PASS" if not id_ip_hits else "FAIL",
            "message": "No 12-digit ID or IPv4 patterns found." if not id_ip_hits else f"Found {len(id_ip_hits)} ID/IP match(es): {', '.join(id_ip_hits[:3])}",
        },
        {
            "control-id": "ML.PRIVACY.CTL04",
            "requirement-id": "ML.PRIVACY.CTL04.AR01",
            "title": "Dataset Deduplication & Completeness",
            "result": "PASS" if (duplicate_count == 0 and missing_count == 0) else "FAIL",
            "message": "Dataset has zero duplicates and zero empty cells." if (duplicate_count == 0 and missing_count == 0) else f"Found {duplicate_count} duplicate row(s) and {missing_count} empty cell(s).",
        },
    ]

    overall = "PASS" if all(e["result"] == "PASS" for e in evaluations) else "FAIL"
    return {
        "metadata": {
            "catalog-id": "ML.PRIVACY",
            "gemara-version": "1.6.0",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "target-dataset": str(csv_path),
        },
        "overall-result": overall,
        "total-rows": len(rows),
        "evaluations": evaluations,
    }

def sanitize_dataset(csv_path: Path, out_csv: Path) -> None:
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        rows = list(reader)

    seen_rows = set()
    clean_rows = []
    for row in rows:
        row_tuple = tuple(row.get(h, "") for h in headers)
        if row_tuple in seen_rows:
            continue
        seen_rows.add(row_tuple)

        cleaned = {}
        for h in headers:
            val = (row.get(h) or "").strip()
            if not val:
                val = "UNKNOWN"
            val = EMAIL_RE.sub("[REDACTED_EMAIL]", val)
            val = PHONE_RE.sub("[REDACTED_PHONE]", val)
            val = ID_OR_IP_RE.sub("[REDACTED_ID]", val)
            cleaned[h] = val
        clean_rows.append(cleaned)

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(clean_rows)

def write_markdown(log: dict, md_path: Path) -> None:
    lines = [
        "# Gemara ML Dataset Privacy Evaluation Report",
        f"- **Catalog:** `{log['metadata']['catalog-id']}` (Gemara `{log['metadata']['gemara-version']}`)",
        f"- **Dataset:** `{log['metadata']['target-dataset']}` ({log['total-rows']} rows)",
        f"- **Overall Verdict:** **{log['overall-result']}**",
        "",
        "| Control ID | Requirement | Result | Details |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for ev in log["evaluations"]:
        lines.append(f"| `{ev['control-id']}` | {ev['title']} | **{ev['result']}** | {ev['message']} |")
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate and sanitize ML CSV datasets against ML.PRIVACY Gemara controls.")
    parser.add_argument("dataset", type=Path, help="Path to CSV dataset")
    parser.add_argument("--json-out", type=Path, default=Path("results/evaluation-log.json"))
    parser.add_argument("--md-out", type=Path, default=Path("results/report.md"))
    parser.add_argument("--anonymize", type=Path, help="Optional path to write a sanitized CSV copy")
    args = parser.parse_args()

    if args.anonymize:
        sanitize_dataset(args.dataset, args.anonymize)
        print(f"Sanitized dataset written -> {args.anonymize}")

    log = evaluate_dataset(args.dataset)
    args.json_out.parent.mkdir(parents=True, exist_ok=True)
    args.md_out.parent.mkdir(parents=True, exist_ok=True)
    args.json_out.write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8")
    write_markdown(log, args.md_out)
    print(f"Overall Verdict: {log['overall-result']} -> saved {args.json_out} and {args.md_out}")

if __name__ == "__main__":
    main()
