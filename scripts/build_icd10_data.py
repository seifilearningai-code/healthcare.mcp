"""
Regenerates data/icd10cm.tsv from the CMS 2025 ICD-10-CM order file.

Source: https://www.cms.gov/files/zip/2025-code-descriptions-tabular-order.zip
(icd10cm_order_2025.txt, fixed-width format documented in icd10OrderFiles.pdf)

Usage:
    curl -sS -o /tmp/icd10.zip https://www.cms.gov/files/zip/2025-code-descriptions-tabular-order.zip
    unzip -o /tmp/icd10.zip icd10cm_order_2025.txt -d /tmp
    python scripts/build_icd10_data.py /tmp/icd10cm_order_2025.txt

Only billable (leaf) codes are kept, matching the 74,260-code billable set.
Output columns: code, description
"""

import sys
from pathlib import Path

OUTPUT_PATH = Path(__file__).parent.parent / "data" / "icd10cm.tsv"


def parse_order_file(path: str):
    rows = []
    with open(path, encoding="latin-1") as f:
        for line in f:
            if len(line) < 77:
                continue
            billable = line[14]
            if billable != "1":
                continue
            raw_code = line[6:13].strip()
            long_desc = line[77:].rstrip("\r\n")
            code = raw_code[:3] + ("." + raw_code[3:] if len(raw_code) > 3 else "")
            rows.append((code, long_desc))
    return rows


def main():
    if len(sys.argv) != 2:
        print(f"usage: {sys.argv[0]} <path-to-icd10cm_order_2025.txt>")
        sys.exit(1)

    rows = parse_order_file(sys.argv[1])
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as out:
        for code, desc in rows:
            out.write(f"{code}\t{desc}\n")

    print(f"wrote {len(rows)} billable codes to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
