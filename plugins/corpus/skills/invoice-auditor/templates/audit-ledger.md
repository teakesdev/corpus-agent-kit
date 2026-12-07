# Invoice audit report format
<!-- generated from skills/invoice-auditor/templates/audit-ledger.md — edit there -->

The script writes two files in `invoice-audit/`. Show the person the summary,
then add "Before you pay" and "Questions for the vendor". Copy every number from
the script's output.

## 1. `audit-summary.md` (written by the script; show it as is)

- A headline: invoices, line items, total billed (per currency), and counts of
  high, medium and low findings.
- "Money at stake", one row per currency, in two columns that never overlap:
  overbilled on charges billed once (math errors and rates above the contract),
  and possible repeat charges (owed only if each was a separate service). The
  last column is what is at stake if every repeat is confirmed. Findings that
  could not be priced are named under the table.
- A findings table: severity, invoice, where (line N, subtotal, tax, total or
  invoice), check code, printed value, expected value, difference, and what to
  do.
- Low notes, the invoices where every check ran with no high or medium
  findings, the folder's files against the extractions (with `--sources`), and
  what was and was not checked.

## 2. `audit-ledger.csv` (written by the script)

One row per line item, plus `invoice`, `subtotal`, `tax` and `total` rows for
every invoice, so the file opens in any spreadsheet as a full ledger.

| Column | Meaning |
|---|---|
| file | the original invoice file |
| vendor, invoice_number, invoice_date, currency | as printed |
| row | `invoice`, `line N`, `subtotal`, `tax` or `total` |
| description, quantity, unit_price | as printed (lines only) |
| printed_amount | the amount on the invoice |
| computed_amount | what the script computed (quantity × price, the sum of the lines, rate × base, the total) |
| difference | printed minus computed, when they differ |
| status | `OK` (every check on the row ran and passed), `NOT CHECKED` (a check could not run) or `FLAG` |
| severity | the most serious finding on the row: High, Medium or Low |
| checks | check codes, separated by `;` |
| note | the findings in words |

Text copied from an invoice can start with `=`, `+`, `-` or `@`, which a
spreadsheet would run as a formula. The script puts an apostrophe in front of
any text cell that starts with one of those (also after spaces, tabs or line
breaks), so the spreadsheet shows it as text. Number columns are left as
numbers.

## 3. "Before you pay" (you add this, after the summary)

At most three bullets, most serious first, each a concrete action with the
script's own numbers, for example:

- Hold $150.00 on INV-2026-1130 and ask the vendor to correct line 3
  (13 × $150.00 is $1,950.00, not $2,100.00).
- Get a W-9 on file before paying.

## 4. "Questions for the vendor" (you add this too)

Each finding only the vendor can settle, as a short question with the script's
numbers, kept apart from the findings you confirmed, for example:

- Line 5 repeats line 2 (KPI workshop, Nov 10, $660.00). Was this a second
  session, or a charge billed twice?

End with one line: "Confirm each high finding against the original invoice
before acting on it. This is not accounting or tax advice."
