---
name: spreadsheet-model-review
description: Reviews CSV exports and tabular models for duplicate headers, ragged rows, empty columns, and mixed types before the file is used in a report or import. Use when checking a spreadsheet export, a finance extract, or a CSV an agent is about to summarize.
version: 1.0.0
author: data-platform
license: Apache-2.0
compatibility: Python 3.11+; CSV exports from Excel, Google Sheets, or warehouse tools
metadata:
  category: data-quality
  complexity: intermediate
  variety: asset-and-script-backed
tools:
  - name: review_workbook.py
    type: script
    description: Scans a CSV for structural and type problems and prints a review report
---

# Spreadsheet Model Review

Review a tabular export before anyone summarizes it, loads it into a warehouse, or pastes it into a decision doc. The script checks structure. You check whether the columns mean what the header says.

## When to Use

- When a user attaches a CSV or asks whether an export is safe to analyze.
- When a finance, billing, or product extract should be checked before a monthly review.
- When an import job failed on a ragged row, a duplicate header, or a column that mixes numbers and text.
- When comparing two exports and you need a column inventory first.

## Procedure

1. **Scan the file:**

   ```bash
   python3 scripts/review_workbook.py assets/sample-ledger.csv
   python3 scripts/review_workbook.py path/to/export.csv --json
   ```

   Exit code `0` means no findings. Exit code `1` means at least one finding. The sample ledger is intentionally dirty so the script has something to report.

2. **Read findings in this order:**
   - Duplicate or blank headers, because later columns are then ambiguous.
   - Ragged rows, because values have shifted into the wrong field.
   - Mixed types inside one column.
   - Empty columns and blank data rows.
3. **Apply the judgment rules** in [references/column-risks.md](references/column-risks.md). The script does not know which column is a currency, an identifier, or a date. You do.
4. **Report with the checklist** in [assets/review-checklist.json](assets/review-checklist.json). Quote the row number from the script. Do not "fix" source data in the summary; say what the producer should correct.

## What the script treats as a type

| Class | Recognition |
| :--- | :--- |
| `empty` | Blank after trim |
| `number` | Integer or decimal, optional leading minus. Thousands separators are not numbers |
| `date` | `YYYY-MM-DD` |
| `text` | Everything else |

A column is mixed when two or more of `number`, `date`, and `text` appear. Empty cells do not create a mix. Identifiers that sometimes look like integers (`00123` vs `123`) are called out in the reference, not by the scanner.

## Limits

- Input is CSV, UTF-8, with the header on the first row. Excel workbooks need to be exported to CSV first.
- The scanner does not evaluate formulas, named ranges, or pivot caches.
- It reads the whole file into memory. For extracts over a few hundred thousand rows, point it at a sample and say so in the report.
