# Column Risks

Use these rules after `review_workbook.py` prints findings. Row numbers in the script are 1-based and include the header row.

## Headers

- Duplicate headers make a column impossible to cite. Ask the producer to rename them before any total is computed.
- A blank header usually means a notes column that was inserted in the sheet and exported. Either name it or drop it.
- Headers that differ only by case or trailing space (`Amount` and `amount `) are different fields to a CSV parser and the same field to a person. Treat that as a producer bug.

## Ragged rows

A row with fewer fields than the header has shifted. Do not assume the last columns are the missing ones. Open that row and compare it with a well-formed neighbor before dropping it.

A row with more fields than the header usually contains an unquoted comma in a free-text column. The producer should quote that field.

## Numbers and identifiers

- Currency columns should be a single `number` class. A `$` or `1,200` is `text` to this scanner. Prefer a plain decimal export (`1200.00`) over formatted currency.
- Leading zeros mean an identifier, not a number. If `account` or `invoice` is detected as `number`, tell the producer to export it as text so `00123` does not become `123`.
- A mix of `number` and `text` in an amount column is a blocked review. Common text values are `n/a`, `-`, and `not-a-number`. Do not coerce them to zero.

## Dates

- The scanner only treats `YYYY-MM-DD` as a date. `01/04/2026` and `4-Jan-2026` are text, and a column of them is consistent text, not a mixed column.
- When a date column is text, say which format you saw and ask for ISO-8601. Do not guess day-month order.

## Empty columns and blank rows

- An empty column is safe to ignore in a summary, and it should be removed from the extract so the next person does not map it.
- A fully blank row is padding from a spreadsheet. Exclude it from counts.
- A row that has some empty required fields (account, amount, posted date) is a data bug. Name the fields. Do not fill them.

## Reporting

Lead with whether the file is usable. A file with only an empty trailing column is usable. A file with ragged rows or mixed amount types is not, until the producer sends a replacement.
