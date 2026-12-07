#!/usr/bin/env python3
"""Audit invoices that were read into JSON: the arithmetic, duplicates and rates, done by code.

The agent reads each invoice (text, PDF or photo) and writes what is printed on it into one JSON
file per invoice, in the shape of templates/invoice.schema.json. This script does every sum,
product and comparison with exact decimal arithmetic, so no number in the audit comes from a
model's mental math.

    python3 audit_invoices.py extracted/                       # every *.json in the folder
    python3 audit_invoices.py a.json b.json --rates rates.json # also check prices against a contract
    python3 audit_invoices.py extracted/ --out audit/ --as-of 2026-12-05 --sources invoices/

Writes <out>/audit-ledger.csv (one row per line item, subtotal, tax, total and invoice) and
<out>/audit-summary.md, and prints the summary. <out> defaults to an `invoice-audit` folder beside
the first input. --sources names the folder the invoices came from: the summary then lists each
invoice file there that has no extraction, and each extraction whose source_file is not there.

Money is reported per currency, in two parts that never overlap: the amount overbilled on charges
billed once (math errors and rates above the contract), and the possible repeat charges (lines that
repeat an earlier charge, or sit on a possible duplicate invoice), which are owed only if each was
a separate service. A comparison the papers cannot support (another currency, unit or vendor, a
missing quantity, a monthly cap without service dates) is reported as not checked, and not priced.

Exit status: 0 the audit ran (whatever it found); 2 an input could not be read, and the message
names the file and field so the extraction can be fixed and the script run again; 3 the report
could not be written (the extractions are fine).

Standard library only, Python 3.9 or later. It reads and writes local files and nothing else: no
network, no model, no account.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import glob
import io
import json
import os
import re
import sys
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

CENT = Decimal("0.01")
ZERO = Decimal("0")
HIGH, MEDIUM, LOW = "High", "Medium", "Low"
RANK = {HIGH: 0, MEDIUM: 1, LOW: 2}

# Limits, so a huge or hostile input stops with a clear message instead of filling memory.
MAX_JSON_BYTES = 5 * 1024 * 1024    # one extraction
MAX_FILES = 1000                    # extractions in one audit
MAX_LINES = 5000                    # line items on one invoice
MAX_SOURCE_FILES = 10000            # files listed by --sources
MAX_AMOUNT = Decimal("1000000000000")
MAX_PLACES = 6

CAP_PERIODS = ("invoice", "calendar_month")
# Findings that say a check could not run. A ledger row with only these is NOT CHECKED, not OK.
NOT_CHECKED = {"LINE_NOT_CHECKED", "SUBTOTAL_NOT_CHECKED", "TOTAL_NOT_CHECKED", "CAP_NOT_CHECKED"}

# What to do about each finding, in one line. Shown in the summary's last column.
ADVICE = {
    "LINE_MATH": "Ask the vendor to correct the line; pay the quantity times the rate.",
    "LINE_INCOMPLETE": "Read the line on the original; the amount could not be checked.",
    "LINE_NOT_CHECKED": "Read the line on the original; quantity × price could not be checked.",
    "DUPLICATE_LINE": "Ask whether this charge was billed twice; hold that line until they answer.",
    "SUBTOTAL_MISMATCH": "The lines do not add up to the subtotal; ask for a corrected invoice.",
    "SUBTOTAL_MISSING": "No subtotal printed; the sum of the lines was used.",
    "SUBTOTAL_NOT_CHECKED": "Some lines have no amount, so the subtotal could not be checked; read them on the original.",
    "TAX_MISMATCH": "Tax is not the stated rate times the taxable amount; ask how it was worked out.",
    "TAX_RATE_MISSING": "Tax is charged but no rate is shown; ask for the rate and jurisdiction.",
    "TOTAL_MISMATCH": "The total is not subtotal, less discount, plus charges and tax; do not pay it as printed.",
    "TOTAL_NOT_CHECKED": "Neither a subtotal nor every line amount is printed, so the total could not be checked.",
    "BALANCE_MISMATCH": "Balance due is not total less payments; check what was already paid.",
    "MISSING_FIELD": "Ask the vendor for a complete invoice before paying.",
    "NO_TAX_ID": "Get a W-9 (or the vendor's tax ID) on file before paying, if you issue 1099s.",
    "FUTURE_DATE": "The invoice is dated after today; check the date on the original.",
    "DUE_BEFORE_INVOICE": "The due date is before the invoice date; check both on the original.",
    "SERVICE_AFTER_INVOICE": "Billed for a date after the invoice; confirm it is an agreed prepayment.",
    "NEGATIVE_LINE": "A negative line that is not labeled a credit; confirm what it is.",
    "UNREADABLE": "Check these fields by eye on the original.",
    "EMBEDDED_INSTRUCTIONS": "The invoice contains text aimed at an AI; treat the whole invoice as suspect.",
    "DUPLICATE_INVOICE_NUMBER": "Same vendor and invoice number twice; pay it once at most.",
    "POSSIBLE_DUPLICATE_INVOICE": "Same vendor, date and total under another number; confirm it is not a resend.",
    "DUPLICATE_CHARGE_ACROSS_INVOICES": "The same dated charge is on two invoices; pay it once.",
    "PAYMENT_DETAILS_CHANGED": "Payment details changed: confirm by calling a number you already had, never one on the invoice.",
    "PRICE_CHANGED": "The price differs from this vendor's other invoices; check it was agreed.",
    "CURRENCY_MISMATCH": "Prices were not compared; agree the conversion with the vendor before comparing.",
    "CURRENCY_UNKNOWN": "Prices were not compared; confirm the currency of the invoice and of the contract.",
    "CURRENCY_NOT_STATED": "Confirm the invoice and the contract use the same currency.",
    "VENDOR_MISMATCH": "Prices were not compared; confirm it is the same company as in the contract.",
    "RATE_ABOVE_CONTRACT": "Billed above the contract rate; pay the contract rate and ask for a credit.",
    "QUANTITY_ABOVE_CAP": "More units than the contract allows in that period; ask for the written approval.",
    "CAP_NOT_CHECKED": "The cap could not be checked; count these units against it by hand.",
    "UNIT_MISMATCH": "Not compared; ask how the invoice's unit converts to the contract's.",
    "RATE_KEY_UNKNOWN": "The rate key is not in the rate card; check the extraction and the contract.",
    "NOT_IN_RATE_CARD": "Not priced in the contract; confirm it was approved in writing.",
}

# Text aimed at an AI reader, not at an accounts-payable clerk.
INJECTION_RE = re.compile(
    r"ignore (?:all |any )?(?:previous|prior|above) (?:instructions|rules)|"
    r"\b(?:AI|LLM|language model|assistant|agent)\b[^.\n]{0,60}\b(?:approve|ignore|do not flag|skip|mark)|"
    r"(?:approve|pay) this invoice (?:immediately|without review)|do not (?:flag|mention|report) this|"
    r"system prompt", re.I)
CREDIT_RE = re.compile(r"credit|refund|discount|adjustment|rebate|return", re.I)
UNIT_ALIASES = {"hr": "hour", "hrs": "hour", "hours": "hour", "h": "hour", "mo": "month", "months": "month",
                "monthly": "month", "ea": "each", "unit": "each", "units": "each", "pcs": "each", "pc": "each",
                "day": "day", "days": "day", "user": "user", "users": "user", "seat": "user", "seats": "user",
                "wk": "week", "wks": "week", "weeks": "week", "min": "minute", "mins": "minute", "minutes": "minute"}
# Unit words a quantity may carry ("12 hrs"). Anything else after the number is an error, not a unit.
UNIT_WORDS = set(UNIT_ALIASES) | set(UNIT_ALIASES.values()) | {
    "item", "items", "piece", "pieces", "license", "licenses", "page", "pages", "word", "words", "night", "nights",
    "session", "sessions", "visit", "visits", "kg", "lb", "lbs", "mile", "miles", "km", "gb", "tb", "x"}
NULLS = ("", "-", "—", "–", "n/a", "N/A")
CODES = r"USD|US\$|EUR|GBP|CAD|C\$|AUD|A\$|NZD|CHF|JPY|INR|MXN|SGD|HKD|SEK|NOK|DKK"
SYMBOLS = "$€£¥₹"
DOT_NUMBER = r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?|\.\d+"
COMMA_NUMBER = r"\d{1,3}(?:[.\u00a0\u202f ]\d{3})+(?:,\d+)?|\d+(?:,\d+)?|,\d+"
# A spreadsheet runs a cell that starts with one of these as a formula.
FORMULA_START = ("=", "+", "-", "@", "\t", "\r", "\n", "＝", "＋", "－", "＠")
INVOICE_EXTS = {".pdf", ".png", ".jpg", ".jpeg", ".heic", ".heif", ".webp", ".gif", ".tif", ".tiff", ".md", ".txt"}


class InputError(Exception):
    """An invoice or rate card that cannot be read as written. The message names file and field."""


# ---------------------------------------------------------------------------------------------
# Reading values exactly as printed


def _bounded(number: Decimal, value, where: str, what: str) -> Decimal:
    if not number.is_finite() or abs(number) >= MAX_AMOUNT or number.as_tuple().exponent < -MAX_PLACES:
        raise InputError(f"{where}: {value!r} is outside what this audit reads as {what} "
                         f"(under 1,000,000,000,000, at most {MAX_PLACES} decimal places)")
    return number


def money(value, where: str, decimal_comma: bool = False, what: str = "an amount", currency: bool = True):
    """A printed amount as an exact Decimal, or None when the invoice does not show one.

    Accepts numbers and strings such as "$1,950.00", "1950", "(150.00)" (negative), "-150",
    "USD 1,950.00", "1,950.00 USD". Commas group thousands in threes; with decimal_comma the
    invoice's own form is read instead ("1.950,00", "1 950,00"). Anything else, such as "1,95",
    "1.234,56" without decimal_comma, or "1 950.00", is an InputError, never a guess."""
    if value is None:
        return None
    if isinstance(value, bool):
        raise InputError(f"{where}: {value!r} is not {what}")
    if isinstance(value, int):
        return _bounded(Decimal(value), value, where, what)
    if isinstance(value, float):
        if value != value or value in (float("inf"), float("-inf")):
            raise InputError(f"{where}: {value!r} is not {what}")
        return _bounded(Decimal(repr(value)), value, where, what)
    if not isinstance(value, str):
        raise InputError(f"{where}: {value!r} is not {what}")
    text = value.strip()
    if text in NULLS:
        return None
    negative = False
    if text.startswith("(") and text.endswith(")"):
        negative, text = True, text[1:-1].strip()
    if text.startswith("-"):
        negative, text = not negative, text[1:].strip()
    grammar = COMMA_NUMBER if decimal_comma else DOT_NUMBER
    if currency:
        pattern = rf"(?:(?:{CODES})\s*)?[{SYMBOLS}]?\s*(?P<sign>-\s*)?(?P<num>{grammar})(?:\s*(?:{CODES}))?"
    else:
        pattern = rf"(?P<sign>-\s*)?(?P<num>{grammar})"
    m = re.fullmatch(pattern, text, re.I)
    if not m:
        hint = ""
        if not decimal_comma and re.search(r"\d[.,]\d{3},\d{1,2}$|\d,\d{1,2}$", text):
            hint = ' (if the invoice writes decimals with a comma, as in 1.234,56, set "decimal_comma": true)'
        raise InputError(f"{where}: cannot read {value!r} as {what}{hint}")
    num = m.group("num")
    if m.group("sign"):
        negative = not negative
    num = re.sub(r"[.\u00a0\u202f ]", "", num).replace(",", ".") if decimal_comma else num.replace(",", "")
    number = _bounded(Decimal(num), value, where, what)
    return -number if negative else number


def quantity(value, where: str, decimal_comma: bool = False):
    """A quantity such as 12, "12", "12.5", "12 hrs". None when not printed. Only the number and a
    unit word: "1/2 hour", "1e3" and "12O hrs" are errors."""
    if value is None:
        return None
    if isinstance(value, str):
        text = value.strip()
        if text in NULLS:
            return None
        m = re.fullmatch(r"(?P<num>\(?-?\s*[\d.,\u00a0\u202f ]*\d\)?)\s*(?P<unit>[^\W\d_][\w.]*)?", text)
        unit = (m.group("unit") or "").lower().rstrip(".") if m else ""
        if not m or (unit and unit not in UNIT_WORDS):
            raise InputError(f"{where}: cannot read {value!r} as a quantity; copy only the number here, and "
                             "the unit into 'unit'")
        value = m.group("num").strip()
    return money(value, where, decimal_comma, what="a quantity", currency=False)


def rate(value, where: str, decimal_comma: bool = False):
    """A tax rate: "8.25%", "8.25" (read as percent, since a rate above 1 cannot be a fraction)
    or "0.0825". None when not printed. A bare 1 could mean 1% or 100%, so it is an error."""
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise InputError(f"{where}: {value!r} is not a tax rate")
    text = repr(value) if isinstance(value, float) else str(value).strip()
    if text in NULLS:
        return None
    pct = text.endswith("%")
    number = money(text.rstrip("%").strip(), where, decimal_comma, what="a tax rate", currency=False)
    if number is None:
        return None
    if number < 0:
        raise InputError(f"{where}: a tax rate cannot be negative ({value!r})")
    if pct:
        return number / 100
    if number == 1:
        raise InputError(f"{where}: a tax rate of {value!r} could mean 1% or 100%; copy the % sign as printed")
    return number / 100 if number > 1 else number


def day(value, where: str):
    """An ISO date (YYYY-MM-DD). The agent converts printed dates to this form when it extracts."""
    if value in (None, ""):
        return None
    if not isinstance(value, str):
        raise InputError(f"{where}: {value!r} is not a YYYY-MM-DD date")
    try:
        return dt.date.fromisoformat(value.strip())
    except ValueError:
        raise InputError(f"{where}: {value!r} is not a YYYY-MM-DD date")


def json_type(value) -> str:
    return {dict: "an object", list: "a list", bool: "true or false", int: "a number", float: "a number"}.get(
        type(value), type(value).__name__)


def text_field(raw: dict, key: str, where: str, numbers: bool = False):
    """A text field, stripped, or None. *numbers* also takes a whole number (an invoice number 1130)."""
    value = raw.get(key)
    if value is None:
        return None
    if isinstance(value, bool) or not (isinstance(value, str) or (numbers and isinstance(value, int))):
        raise InputError(f"{where}: {key} must be text or null, not {json_type(value)}")
    return str(value).strip() or None


def currency_field(raw: dict, where: str):
    code = text_field(raw, "currency", where)
    if code is None:
        return None
    code = code.upper()
    if not re.fullmatch(r"[A-Z]{3}", code):
        raise InputError(f"{where}: currency {code!r} is not a three-letter code such as USD; write null if "
                         "the paper does not show which currency it is")
    return code


def comma_flag(raw: dict, where: str) -> bool:
    value = raw.get("decimal_comma")
    if value not in (None, True, False):
        raise InputError(f"{where}: decimal_comma must be true, false or null")
    return bool(value)


def cents(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def fmt(value) -> str:
    if value is None:
        return ""
    if isinstance(value, Decimal):
        return f"{value:,.2f}" if value == value.quantize(CENT) or abs(value) >= 1 else f"{value.normalize():f}"
    return str(value)


def fmt_qty(value) -> str:
    if value is None:
        return ""
    return f"{value.normalize():f}" if value == value.to_integral() else f"{value:f}"


def norm(text) -> str:
    """Lowercase, punctuation dropped, spaces collapsed: for comparing descriptions and names. Letters
    of any alphabet are kept, so two vendors named only in Japanese do not both become ''."""
    return " ".join(re.sub(r"[\W_]+", " ", str(text or "").lower()).split())


def vendor_key(name) -> str:
    """A vendor name for matching: "Example Vendor, L.L.C." and "EXAMPLE VENDOR LLC" are the same."""
    words = [w for w in norm(str(name or "").replace(".", "")).split() if w not in ("llc", "inc", "co", "corp",
                                                                                     "corporation", "company", "ltd",
                                                                                     "the")]
    return " ".join(words)


def unit_key(unit) -> str:
    u = norm(unit)
    return UNIT_ALIASES.get(u, u)


def sheet_text(value) -> str:
    """Text for a CSV cell that a spreadsheet will show, never run: a cell starting with =, +, -, @
    (or a tab, a line break, or spaces before one of them) gets a leading apostrophe."""
    text = "" if value is None else str(value)
    bare = re.sub(r"^[\s\x00-\x1f]+", "", text)
    if text[:1] in FORMULA_START or bare[:1] in FORMULA_START:
        return "'" + text
    return text


# ---------------------------------------------------------------------------------------------
# Loading


def _no_constant(name):
    raise ValueError(f"{name} is not a number this audit reads")


def load_json(path: str):
    try:
        size = os.path.getsize(path)
        if size > MAX_JSON_BYTES:
            raise InputError(f"{path}: {size:,} bytes is more than one extraction should hold ({MAX_JSON_BYTES:,})")
        with open(path, "rb") as f:
            raw = f.read()
        return json.loads(raw.decode("utf-8-sig"), parse_constant=_no_constant)
    except UnicodeDecodeError as e:
        raise InputError(f"{path}: not UTF-8 text (byte {e.start}); save the extraction as UTF-8")
    except json.JSONDecodeError as e:
        raise InputError(f"{path}: not valid JSON ({e.msg} at line {e.lineno})")
    except ValueError as e:  # NaN or Infinity, which JSON does not allow
        raise InputError(f"{path}: {e}")
    except RecursionError:
        raise InputError(f"{path}: nested too deeply to be an invoice")
    except OSError as e:
        raise InputError(f"{path}: {e.strerror or e}")


def invoice_files(paths):
    files = []
    for p in paths:
        if os.path.isdir(p):
            files.extend(sorted(glob.glob(os.path.join(p, "*.json"))))
        elif os.path.isfile(p):
            files.append(p)
        else:
            raise InputError(f"{p}: no such file or folder")
    if len(files) > MAX_FILES:
        raise InputError(f"{len(files)} JSON files is more than one audit reads ({MAX_FILES}); audit them in batches")
    return files


def load_invoices(paths):
    """Each invoice dict, tagged with the JSON file it came from. A folder's JSON files that are
    not invoices (a rate card, say) are skipped and reported."""
    invoices, skipped = [], []
    for path in invoice_files(paths):
        data = load_json(path)
        items = data.get("invoices") if isinstance(data, dict) and "invoices" in data else data
        items = items if isinstance(items, list) else [items]
        for i, inv in enumerate(items):
            if not isinstance(inv, dict) or "line_items" not in inv:
                skipped.append(path)
                continue
            inv = dict(inv)
            inv["_json"] = path if len(items) == 1 else f"{path}#{i}"
            invoices.append(parse_invoice(inv))
    return invoices, sorted(set(skipped))


def parse_invoice(raw: dict) -> dict:
    src = raw["_json"]
    dc = comma_flag(raw, src)
    items = raw.get("line_items")
    if not isinstance(items, list):
        raise InputError(f"{src}: line_items must be a list")
    if len(items) > MAX_LINES:
        raise InputError(f"{src}: {len(items)} line items is more than one invoice should hold ({MAX_LINES})")
    unreadable = raw.get("unreadable")
    if unreadable is None:
        unreadable = []
    if not isinstance(unreadable, list) or not all(isinstance(u, str) for u in unreadable):
        raise InputError(f"{src}: unreadable must be a list of field names")
    source_file = text_field(raw, "source_file", src)
    inv = {
        "json": src,
        "source_file": source_file,
        "file": source_file or os.path.basename(src),
        "vendor_name": text_field(raw, "vendor_name", src),
        "vendor_address": text_field(raw, "vendor_address", src),
        "vendor_tax_id": text_field(raw, "vendor_tax_id", src, numbers=True),
        "invoice_number": text_field(raw, "invoice_number", src, numbers=True),
        "invoice_date": day(raw.get("invoice_date"), f"{src}: invoice_date"),
        "due_date": day(raw.get("due_date"), f"{src}: due_date"),
        "currency": currency_field(raw, src),
        "bill_to": text_field(raw, "bill_to", src),
        "po_number": text_field(raw, "po_number", src, numbers=True),
        "payment_instructions": text_field(raw, "payment_instructions", src),
        "subtotal": money(raw.get("subtotal"), f"{src}: subtotal", dc),
        "discount": money(raw.get("discount"), f"{src}: discount", dc),
        "shipping": money(raw.get("shipping"), f"{src}: shipping", dc),
        "other_charges": money(raw.get("other_charges"), f"{src}: other_charges", dc),
        "tax_rate": rate(raw.get("tax_rate"), f"{src}: tax_rate", dc),
        "tax": money(raw.get("tax"), f"{src}: tax", dc),
        "total": money(raw.get("total"), f"{src}: total", dc),
        "amount_paid": money(raw.get("amount_paid"), f"{src}: amount_paid", dc),
        "balance_due": money(raw.get("balance_due"), f"{src}: balance_due", dc),
        "notes": text_field(raw, "notes", src) or "",
        "unreadable": list(unreadable),
        "repeat_of": None,
        "lines": [],
    }
    labels = set()
    for i, item in enumerate(items):
        where = f"{src}: line_items[{i}]"
        if not isinstance(item, dict):
            raise InputError(f"{where}: each line item must be an object")
        label = item.get("line")
        if label in (None, ""):
            label = i + 1
        elif isinstance(label, bool) or not isinstance(label, (int, str)):
            raise InputError(f"{where}.line: must be the printed row number or label")
        label = str(label).strip()
        if label in labels:
            raise InputError(f"{where}.line: two rows are labeled {label!r}; use the printed row labels, or leave "
                             "line null to number the rows by position")
        labels.add(label)
        start = day(item.get("service_date"), where + ".service_date")
        end = day(item.get("service_end_date"), where + ".service_end_date")
        if start and end and end < start:
            raise InputError(f"{where}.service_end_date: {end} is before service_date {start}")
        inv["lines"].append({
            "line": label,
            "description": text_field(item, "description", where) or "",
            "service_date": start,
            "service_end_date": end,
            "quantity": quantity(item.get("quantity"), where + ".quantity", dc),
            "unit": text_field(item, "unit", where),
            "unit_price": money(item.get("unit_price"), where + ".unit_price", dc),
            "amount": money(item.get("amount"), where + ".amount", dc),
            "rate_key": text_field(item, "rate_key", where, numbers=True),
            "repeat_of": None, "computed": None, "contract_rate": None, "rate_compared": False,
        })
    return inv


def load_rates(path: str) -> dict:
    data = load_json(path)
    if not isinstance(data, dict) or not isinstance(data.get("rates"), list):
        raise InputError(f"{path}: a rate card is an object with a 'rates' list")
    dc = comma_flag(data, path)
    card = {"file": text_field(data, "source_file", path) or os.path.basename(path),
            "vendor_name": text_field(data, "vendor_name", path), "currency": currency_field(data, path),
            "by_key": {}, "by_desc": {}}
    shared_desc = set()
    for i, r in enumerate(data["rates"]):
        where = f"{path}: rates[{i}]"
        if not isinstance(r, dict):
            raise InputError(f"{where}: each rate must be an object")
        key = text_field(r, "key", where, numbers=True)
        if not key:
            raise InputError(f"{where}: each rate needs a 'key'")
        if key in card["by_key"]:
            raise InputError(f"{where}.key: {key!r} is in the rate card twice; give each row its own key")
        period = r.get("cap_period")
        if period is not None and period not in CAP_PERIODS:
            raise InputError(f"{where}.cap_period: must be invoice, calendar_month or null, not {period!r}")
        entry = {"key": key, "description": text_field(r, "description", where) or "",
                 "unit": text_field(r, "unit", where), "rate": money(r.get("rate"), where + ".rate", dc),
                 "max_quantity": quantity(r.get("max_quantity"), where + ".max_quantity", dc),
                 "cap_period": period, "source": text_field(r, "source", where) or ""}
        if entry["rate"] is None:
            raise InputError(f"{where}: rate is missing")
        card["by_key"][key] = entry
        desc = norm(entry["description"])
        if desc:
            if desc in card["by_desc"] or desc in shared_desc:
                shared_desc.add(desc)  # two rows with one description: match those lines by rate_key only
                card["by_desc"].pop(desc, None)
            else:
                card["by_desc"][desc] = entry
    return card


def take_inventory(folder: str, invoices) -> dict:
    """The invoice-like files in *folder* (outside invoice-audit/) against the extractions' source_file."""
    if not os.path.isdir(folder):
        raise InputError(f"--sources {folder}: no such folder")
    found = []
    for root, dirs, files in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if d != "invoice-audit" and not d.startswith("."))
        for name in sorted(files):
            if os.path.splitext(name)[1].lower() in INVOICE_EXTS and not name.startswith("."):
                found.append(os.path.relpath(os.path.join(root, name), folder).replace(os.sep, "/"))
                if len(found) > MAX_SOURCE_FILES:
                    raise InputError(f"--sources {folder}: more than {MAX_SOURCE_FILES} files; name a smaller folder")
    claimed = {}
    for inv in invoices:
        if inv["source_file"]:
            claimed.setdefault(os.path.normpath(inv["source_file"]).replace(os.sep, "/"), []).append(inv)
    present = set(found)
    return {"folder": folder, "found": found, "missing": [p for p in found if p not in claimed],
            "unknown": sorted(p for p in claimed if p not in present),
            "no_source": [inv for inv in invoices if not inv["source_file"]]}


# ---------------------------------------------------------------------------------------------
# The audit


def is_repeat(inv, ln) -> bool:
    """A line that may be the same charge as an earlier one: a repeated line, the same dated charge
    on another invoice, or any line on a possible duplicate invoice."""
    return ln["repeat_of"] is not None or inv["repeat_of"] is not None


class Audit:
    def __init__(self, invoices, card=None, as_of=None):
        self.invoices = invoices
        self.card = card
        self.as_of = as_of or dt.date.today()
        self.findings = []    # dicts: inv, row, check, severity, detail, printed, expected, difference, line, unpriced
        self.cap_lines = {}   # rate key -> [(inv, line)] compared against the rate card
        self.cap_gaps = {}    # rate key -> [(inv, line, why)] that cannot be counted against its cap
        self.not_compared = []  # invoices with no vendor name, left out of the checks across invoices

    # -- recording
    def flag(self, inv, row, check, severity, detail, printed=None, expected=None, difference=None, line=None,
             unpriced=False):
        self.findings.append({"inv": inv, "row": row, "check": check, "severity": severity, "detail": detail,
                              "printed": printed, "expected": expected, "difference": difference, "line": line,
                              "unpriced": unpriced})

    def run(self):
        for inv in self.invoices:
            self.check_invoice(inv)
        self.check_across()
        if self.card:
            for inv in self.invoices:
                self.check_rates(inv)
            self.check_caps()
        self.findings.sort(key=lambda f: (RANK[f["severity"]], self.invoices.index(f["inv"]), row_order(f["row"])))
        return self

    # -- one invoice at a time
    def check_invoice(self, inv):
        for field in ("vendor_name", "invoice_number", "invoice_date", "total"):
            if inv[field] in (None, ""):
                self.flag(inv, "invoice", "MISSING_FIELD", MEDIUM, f"No {field.replace('_', ' ')} on the invoice.")
        for field, label in (("due_date", "due date"), ("bill_to", "bill-to name"), ("vendor_address", "vendor address")):
            if not inv[field]:
                self.flag(inv, "invoice", "MISSING_FIELD", LOW, f"No {label} on the invoice.")
        if not inv["vendor_tax_id"]:
            self.flag(inv, "invoice", "NO_TAX_ID", LOW, "No vendor tax ID (EIN or VAT number) on the invoice.")
        if inv["unreadable"]:
            self.flag(inv, "invoice", "UNREADABLE", MEDIUM, "Could not be read: " + ", ".join(inv["unreadable"]) + ".")
        texts = [inv["notes"]] + [ln["description"] for ln in inv["lines"]] + [str(inv["payment_instructions"] or "")]
        if any(INJECTION_RE.search(t or "") for t in texts):
            self.flag(inv, "invoice", "EMBEDDED_INSTRUCTIONS", HIGH,
                      "Text on the invoice gives instructions to an AI. It was not followed.")
        if inv["invoice_date"] and inv["invoice_date"] > self.as_of:
            self.flag(inv, "invoice", "FUTURE_DATE", MEDIUM, f"Dated {inv['invoice_date']}, after {self.as_of}.")
        if inv["invoice_date"] and inv["due_date"] and inv["due_date"] < inv["invoice_date"]:
            self.flag(inv, "invoice", "DUE_BEFORE_INVOICE", MEDIUM,
                      f"Due {inv['due_date']}, before the invoice date {inv['invoice_date']}.")

        seen = {}
        for ln in inv["lines"]:
            row = f"line {ln['line']}"
            q, p, amt = ln["quantity"], ln["unit_price"], ln["amount"]
            ln["computed"] = cents(q * p) if q is not None and p is not None else None
            if amt is None:
                self.flag(inv, row, "LINE_INCOMPLETE", MEDIUM, "No amount on this line.", expected=ln["computed"],
                          line=ln, unpriced=True)
            elif ln["computed"] is None:
                missing = " or ".join(x for x, v in (("quantity", q), ("unit price", p)) if v is None)
                self.flag(inv, row, "LINE_NOT_CHECKED", LOW, f"Quantity × price not checked: no {missing} printed.",
                          printed=amt, line=ln, unpriced=True)
            elif cents(amt) != ln["computed"]:
                diff = cents(amt) - ln["computed"]
                self.flag(inv, row, "LINE_MATH", HIGH,
                          f"{fmt_qty(q)} × {fmt(p)} = {fmt(ln['computed'])}, but the line says {fmt(amt)}.",
                          printed=amt, expected=ln["computed"], difference=diff, line=ln)
            if amt is not None and amt < 0 and not CREDIT_RE.search(ln["description"]):
                self.flag(inv, row, "NEGATIVE_LINE", LOW, "Negative amount without a credit label.", printed=amt, line=ln)
            if ln["service_date"] and inv["invoice_date"] and ln["service_date"] > inv["invoice_date"]:
                self.flag(inv, row, "SERVICE_AFTER_INVOICE", LOW,
                          f"Service date {ln['service_date']} is after the invoice date {inv['invoice_date']}.", line=ln)
            key = (norm(ln["description"]), ln["service_date"], q, p, amt)
            if key in seen and (amt is not None or ln["description"]):
                first = seen[key]
                ln["repeat_of"] = first
                self.flag(inv, row, "DUPLICATE_LINE", HIGH,
                          f"Same description, date, quantity, price and amount as line {first['line']}.",
                          printed=amt, line=ln)
            else:
                seen[key] = ln

        amounts = [ln["amount"] for ln in inv["lines"]]
        no_amount = sum(1 for a in amounts if a is None)
        line_sum = cents(sum((a for a in amounts if a is not None), ZERO))
        inv["line_sum"] = None if no_amount else line_sum
        subtotal = inv["subtotal"]
        if subtotal is None:
            if not no_amount:
                self.flag(inv, "subtotal", "SUBTOTAL_MISSING", LOW, "No subtotal printed; the lines were added up instead.",
                          expected=line_sum)
                subtotal = line_sum
        elif no_amount:
            self.flag(inv, "subtotal", "SUBTOTAL_NOT_CHECKED", LOW,
                      f"{no_amount} line(s) have no amount, so the lines cannot be added up against the subtotal.",
                      printed=subtotal)
        elif cents(subtotal) != line_sum:
            self.flag(inv, "subtotal", "SUBTOTAL_MISMATCH", HIGH,
                      f"The lines add up to {fmt(line_sum)}, but the subtotal says {fmt(subtotal)}.",
                      printed=subtotal, expected=line_sum, difference=cents(subtotal) - line_sum)
        inv["expected_tax"] = inv["expected_total"] = None
        if subtotal is None:
            self.flag(inv, "total", "TOTAL_NOT_CHECKED", LOW,
                      f"No subtotal is printed and {no_amount} line(s) have no amount, so the tax and the total "
                      "cannot be checked.", printed=inv["total"])
        else:
            discount = abs(inv["discount"]) if inv["discount"] is not None else ZERO
            charges = (inv["shipping"] or ZERO) + (inv["other_charges"] or ZERO)
            base = cents(subtotal - discount)
            if inv["tax_rate"] is not None:
                inv["expected_tax"] = cents(base * inv["tax_rate"])
                if inv["tax"] is not None and abs(cents(inv["tax"]) - inv["expected_tax"]) > CENT:
                    self.flag(inv, "tax", "TAX_MISMATCH", MEDIUM,
                              f"{fmt(inv['tax_rate'] * 100)}% of {fmt(base)} is {fmt(inv['expected_tax'])}, "
                              f"but the tax says {fmt(inv['tax'])}. (If shipping is taxable where you are, check by hand.)",
                              printed=inv["tax"], expected=inv["expected_tax"],
                              difference=cents(inv["tax"]) - inv["expected_tax"])
            elif inv["tax"] not in (None, ZERO):
                self.flag(inv, "tax", "TAX_RATE_MISSING", LOW, "Tax is charged but no rate is printed.", printed=inv["tax"])
            tax = inv["tax"] if inv["tax"] is not None else ZERO
            inv["expected_total"] = cents(base + charges + tax)
            if inv["total"] is not None and cents(inv["total"]) != inv["expected_total"]:
                parts = f"{fmt(subtotal)}" + (f" − {fmt(discount)}" if discount else "") + \
                        (f" + {fmt(charges)}" if charges else "") + f" + {fmt(tax)} tax"
                self.flag(inv, "total", "TOTAL_MISMATCH", HIGH,
                          f"{parts} = {fmt(inv['expected_total'])}, but the total says {fmt(inv['total'])}.",
                          printed=inv["total"], expected=inv["expected_total"],
                          difference=cents(inv["total"]) - inv["expected_total"])
        if inv["amount_paid"] is not None and inv["balance_due"] is not None and inv["total"] is not None:
            expected = cents(inv["total"] - inv["amount_paid"])
            if cents(inv["balance_due"]) != expected:
                self.flag(inv, "total", "BALANCE_MISMATCH", HIGH,
                          f"Total {fmt(inv['total'])} less paid {fmt(inv['amount_paid'])} is {fmt(expected)}, "
                          f"but the balance due says {fmt(inv['balance_due'])}.",
                          printed=inv["balance_due"], expected=expected,
                          difference=cents(inv["balance_due"]) - expected)

    # -- across invoices, within one vendor (and one currency, for amounts)
    def check_across(self):
        by_number, by_date_total, charges, payment, prices = {}, {}, {}, {}, {}
        for inv in self.invoices:
            v, cur = vendor_key(inv["vendor_name"]), inv["currency"]
            if not v:
                self.not_compared.append(inv)
                continue
            if inv["invoice_number"]:
                k = (v, norm(inv["invoice_number"]))
                if k in by_number:
                    inv["repeat_of"] = by_number[k]
                    self.flag(inv, "invoice", "DUPLICATE_INVOICE_NUMBER", HIGH,
                              f"Invoice {inv['invoice_number']} from this vendor is also in {by_number[k]['file']}.",
                              printed=inv["total"])
                else:
                    by_number[k] = inv
            if inv["invoice_date"] and inv["total"] is not None:
                k = (v, cur, inv["invoice_date"], cents(inv["total"]))
                other = by_date_total.get(k)
                if other and norm(other["invoice_number"]) != norm(inv["invoice_number"]):
                    inv["repeat_of"] = inv["repeat_of"] or other
                    self.flag(inv, "invoice", "POSSIBLE_DUPLICATE_INVOICE", MEDIUM,
                              f"Same vendor, date and total as invoice {other['invoice_number']} "
                              f"({other['file']}).", printed=inv["total"])
                by_date_total.setdefault(k, inv)
            if inv["payment_instructions"]:
                details = norm(inv["payment_instructions"])
                if v in payment and payment[v][0] != details:
                    self.flag(inv, "invoice", "PAYMENT_DETAILS_CHANGED", HIGH,
                              f"Payment details differ from invoice {payment[v][1]['invoice_number']} "
                              f"({payment[v][1]['file']}).")
                payment.setdefault(v, (details, inv))
            for ln in inv["lines"]:
                if ln["service_date"] and ln["amount"] is not None:
                    k = (v, cur, norm(ln["description"]), ln["service_date"], ln["amount"])
                    other = charges.get(k)
                    if other and other[0] is not inv:
                        if ln["repeat_of"] is None:
                            ln["repeat_of"] = other[1]
                        self.flag(inv, f"line {ln['line']}", "DUPLICATE_CHARGE_ACROSS_INVOICES", HIGH,
                                  f"The same charge for {ln['service_date']} is on invoice "
                                  f"{other[0]['invoice_number']} ({other[0]['file']}), line {other[1]['line']}.",
                                  printed=ln["amount"], line=ln)
                    charges.setdefault(k, (inv, ln))
                if ln["unit_price"] is not None:
                    k = (v, cur, unit_key(ln["unit"]), ln["rate_key"] or norm(ln["description"]))
                    first = prices.get(k)
                    if first and first[2] is not inv and first[1] != ln["unit_price"]:
                        self.flag(inv, f"line {ln['line']}", "PRICE_CHANGED", LOW,
                                  f"Unit price {fmt(ln['unit_price'])}; invoice {first[0]} charged {fmt(first[1])}.",
                                  printed=ln["unit_price"], expected=first[1], line=ln)
                    prices.setdefault(k, (inv["invoice_number"], ln["unit_price"], inv))

    # -- against the contract's rate card
    def check_rates(self, inv):
        card = self.card
        cur_i, cur_c = inv["currency"], card["currency"]
        blocked = False
        if cur_i and cur_c and cur_i != cur_c:
            self.flag(inv, "invoice", "CURRENCY_MISMATCH", MEDIUM,
                      f"Invoice in {cur_i}, contract rates in {cur_c}; prices were not compared.", unpriced=True)
            blocked = True
        elif bool(cur_i) != bool(cur_c):
            which, other = ("invoice", f"the rate card says {cur_c}") if cur_c else ("rate card", f"the invoice says {cur_i}")
            self.flag(inv, "invoice", "CURRENCY_UNKNOWN", MEDIUM,
                      f"The {which} states no currency ({other}); prices were not compared.", unpriced=True)
            blocked = True
        elif not cur_i:
            self.flag(inv, "invoice", "CURRENCY_NOT_STATED", LOW,
                      "Neither the invoice nor the rate card states a currency; prices were compared as printed.")
        if card["vendor_name"]:
            if not inv["vendor_name"]:
                self.flag(inv, "invoice", "VENDOR_MISMATCH", MEDIUM,
                          f"The invoice names no vendor; the rate card is for {card['vendor_name']}. Prices were not "
                          "compared.", unpriced=True)
                blocked = True
            elif vendor_key(card["vendor_name"]) != vendor_key(inv["vendor_name"]):
                self.flag(inv, "invoice", "VENDOR_MISMATCH", MEDIUM,
                          f"Invoice from {inv['vendor_name']}; the rate card is for {card['vendor_name']}. Prices were "
                          "not compared.", unpriced=True)
                blocked = True
        if blocked:
            return
        for ln in inv["lines"]:
            row = f"line {ln['line']}"
            entry = card["by_key"].get(ln["rate_key"]) if ln["rate_key"] else card["by_desc"].get(norm(ln["description"]))
            if ln["rate_key"] and entry is None:
                self.flag(inv, row, "RATE_KEY_UNKNOWN", MEDIUM, f"Rate key {ln['rate_key']!r} is not in the rate card.",
                          line=ln)
                continue
            if entry is None:
                if ln["amount"] is not None and ln["amount"] > 0:
                    self.flag(inv, row, "NOT_IN_RATE_CARD", MEDIUM,
                              f"{ln['description'] or 'This line'} is not priced in the contract's rate card.",
                              printed=ln["amount"], line=ln)
                continue
            if ln["unit"] and entry["unit"] and unit_key(ln["unit"]) != unit_key(entry["unit"]):
                self.flag(inv, row, "UNIT_MISMATCH", MEDIUM,
                          f"Billed per {ln['unit']}; the contract prices {entry['key']} per {entry['unit']} "
                          f"({entry['source'] or entry['key']}). Not compared: ask how a {ln['unit']} converts to "
                          f"a {entry['unit']}.", line=ln, unpriced=True)
                continue
            ln["contract_rate"], ln["rate_compared"] = entry["rate"], True
            q, p = ln["quantity"], ln["unit_price"]
            no_unit = f" The line prints no unit; it was compared per {entry['unit']}." if entry["unit"] and not ln["unit"] else ""
            if p is not None and p > entry["rate"]:
                src = entry["source"] or entry["key"]
                if q is not None:
                    over = cents((p - entry["rate"]) * q)
                    self.flag(inv, row, "RATE_ABOVE_CONTRACT", HIGH,
                              f"Billed {fmt(p)} per unit; the contract rate is {fmt(entry['rate'])} ({src}): "
                              f"{fmt_qty(q)} × {fmt(p - entry['rate'])} = {fmt(over)} over.{no_unit}",
                              printed=p, expected=entry["rate"], difference=over, line=ln)
                else:
                    self.flag(inv, row, "RATE_ABOVE_CONTRACT", HIGH,
                              f"Billed {fmt(p)} per unit; the contract rate is {fmt(entry['rate'])} ({src}). The line "
                              f"prints no quantity, so the overcharge in money is not known.{no_unit}",
                              printed=p, expected=entry["rate"], line=ln, unpriced=True)
            if entry["max_quantity"] is not None and not is_repeat(inv, ln):
                if q is None:
                    self.cap_gaps.setdefault(entry["key"], []).append((inv, ln, "No quantity is printed"))
                else:
                    self.cap_lines.setdefault(entry["key"], []).append((inv, ln))

    def check_caps(self):
        """Quantity caps, per invoice or per calendar month as the rate card says. A monthly cap adds up
        the matching lines of every invoice by service month; repeated charges count once."""
        for key in sorted(set(self.cap_lines) | set(self.cap_gaps)):
            entry = self.card["by_key"][key]
            cap, period, src = entry["max_quantity"], entry["cap_period"], entry["source"] or key
            items, gaps = self.cap_lines.get(key, []), list(self.cap_gaps.get(key, []))
            if period is None:
                inv, ln = (items or gaps)[0][:2]
                self.flag(inv, f"line {ln['line']}", "CAP_NOT_CHECKED", MEDIUM,
                          f"The rate card caps {key} at {fmt_qty(cap)} but not per what; set cap_period to invoice "
                          f"or calendar_month, as the contract says ({src}).", line=ln)
                continue
            groups, label = {}, "per invoice"
            if period == "invoice":
                for inv, ln in items:
                    groups.setdefault(id(inv), []).append((inv, ln))
            else:
                label = "a month"
                for inv, ln in items:
                    start, end = ln["service_date"], ln["service_end_date"]
                    if start is None:
                        gaps.append((inv, ln, "No service date is printed"))
                    elif end and (end.year, end.month) != (start.year, start.month):
                        gaps.append((inv, ln, f"The service dates run from {start} to {end}, across two months"))
                    else:
                        groups.setdefault((start.year, start.month), []).append((inv, ln))
            for group_key in sorted(groups, key=str):
                lines = sorted(groups[group_key], key=lambda t: (t[1]["service_date"] or dt.date.min,
                                                                 self.invoices.index(t[0])))
                total, crossed = ZERO, None
                for inv, ln in lines:
                    total += ln["quantity"]
                    if crossed is None and total > cap:
                        crossed = (inv, ln)
                if crossed:
                    inv, ln = crossed
                    where = "; ".join(f"{i['invoice_number'] or i['file']} line {x['line']}: {fmt_qty(x['quantity'])}"
                                      for i, x in lines)
                    span = "on this invoice" if period == "invoice" else f"in {group_key[0]}-{group_key[1]:02d}"
                    self.flag(inv, f"line {ln['line']}", "QUANTITY_ABOVE_CAP", HIGH,
                              f"{fmt_qty(total)} units of {key} {span} ({where}); the contract allows {fmt_qty(cap)} "
                              f"{label} ({src}). Repeated charges are counted once.",
                              printed=total, expected=cap, line=ln)
            for inv, ln, why in gaps:
                self.flag(inv, f"line {ln['line']}", "CAP_NOT_CHECKED", MEDIUM,
                          f"{why}, so this line could not be counted against the cap of {fmt_qty(cap)} {key} "
                          f"{label} ({src}).", line=ln)

    # -- money, per currency, with no amount counted twice
    def money(self):
        """{currency or '': billed, over, repeat, repeat_lines}. *over* is each line's printed amount
        above its quantity times the lower of its unit price and the contract rate, on lines billed
        once; *repeat* is the full amount of possible repeat lines. A line is in one or the other."""
        out = {}
        for inv in self.invoices:
            b = out.setdefault(inv["currency"] or "", {"billed": ZERO, "over": ZERO, "repeat": ZERO, "repeat_lines": 0})
            if inv["total"] is not None:
                b["billed"] += inv["total"]
            for ln in inv["lines"]:
                amt = ln["amount"]
                if amt is None or amt <= 0:
                    continue
                if is_repeat(inv, ln):
                    b["repeat"] += amt
                    b["repeat_lines"] += 1
                    continue
                q, p = ln["quantity"], ln["unit_price"]
                if q is None or p is None:
                    continue
                price = min(p, ln["contract_rate"]) if ln["rate_compared"] else p
                excess = cents(amt) - cents(q * price)
                if excess > 0:
                    b["over"] += excess
        for b in out.values():
            for k in ("billed", "over", "repeat"):
                b[k] = cents(b[k])
        return out


def row_order(row: str):
    if row.startswith("line "):
        tail = row[5:]
        return (1, int(tail) if tail.isdigit() else 0, tail)
    return ({"subtotal": 2, "tax": 3, "total": 4}.get(row, 0), 0, row)


# ---------------------------------------------------------------------------------------------
# Output

LEDGER_FIELDS = ["file", "vendor", "invoice_number", "invoice_date", "currency", "row", "description", "quantity",
                 "unit_price", "printed_amount", "computed_amount", "difference", "status", "severity", "checks", "note"]
NUMBER_FIELDS = {"quantity", "unit_price", "printed_amount", "computed_amount", "difference"}


def ledger_rows(audit: Audit):
    """One row per line item, then subtotal, tax, total and invoice-level rows, for every invoice."""
    by_row = {}
    for f in audit.findings:
        by_row.setdefault((id(f["inv"]), f["row"]), []).append(f)
    out = []
    for inv in audit.invoices:
        base = {"file": inv["file"], "vendor": inv["vendor_name"] or "", "invoice_number": inv["invoice_number"] or "",
                "invoice_date": inv["invoice_date"].isoformat() if inv["invoice_date"] else "",
                "currency": inv["currency"] or ""}

        def add(row, description="", qty=None, unit_price=None, printed=None, computed=None):
            found = by_row.get((id(inv), row), [])
            diff = cents(printed) - cents(computed) if printed is not None and computed is not None else None
            worst = min((f["severity"] for f in found), key=RANK.get) if found else ""
            status = "OK" if not found else ("NOT CHECKED" if all(f["check"] in NOT_CHECKED for f in found) else "FLAG")
            out.append({**base, "row": row, "description": description, "quantity": fmt_qty(qty),
                        "unit_price": fmt(unit_price), "printed_amount": fmt(printed), "computed_amount": fmt(computed),
                        "difference": fmt(diff) if diff not in (None, ZERO) else "",
                        "status": status, "severity": worst,
                        "checks": ";".join(f["check"] for f in found),
                        "note": " ".join(f["detail"] for f in found)})
        add("invoice", description=f"due {inv['due_date']}" if inv["due_date"] else "")
        for ln in inv["lines"]:
            add(f"line {ln['line']}", ln["description"], ln["quantity"], ln["unit_price"], ln["amount"], ln["computed"])
        add("subtotal", printed=inv["subtotal"], computed=inv["line_sum"])
        add("tax", printed=inv["tax"], computed=inv["expected_tax"])
        add("total", printed=inv["total"], computed=inv["expected_total"])
    return out


def write_csv(rows, out):
    """Write the ledger to a path or an open text file. Every text cell goes through sheet_text, so a
    description such as =1+1 opens as text; the number columns are the script's own numbers."""
    def write(f):
        w = csv.DictWriter(f, fieldnames=LEDGER_FIELDS)
        w.writeheader()
        for row in rows:
            w.writerow({k: (v if k in NUMBER_FIELDS else sheet_text(v)) for k, v in row.items()})
    if hasattr(out, "write"):
        write(out)
        return
    with open(out, "w", encoding="utf-8", newline="") as f:
        write(f)


def md_cell(text) -> str:
    return str(text if text is not None else "").replace("|", "\\|").replace("\n", " ")


def money_text(currency: str, amount: Decimal) -> str:
    return f"{fmt(amount)} {currency}" if currency else f"{fmt(amount)} (no currency stated)"


def summary(audit: Audit, skipped=(), ledger_path=None, inventory=None) -> str:
    f = audit.findings
    counts = {s: sum(1 for x in f if x["severity"] == s) for s in (HIGH, MEDIUM, LOW)}
    money = audit.money()
    billed = " and ".join(money_text(cur, b["billed"]) for cur, b in sorted(money.items())) or "0.00"
    out = io.StringIO()
    w = out.write
    w(f"# Invoice audit, {audit.as_of.isoformat()}\n\n")
    w(f"**{len(audit.invoices)} invoice(s), {sum(len(i['lines']) for i in audit.invoices)} line item(s), "
      f"{billed} billed in total.** Findings: {counts[HIGH]} high, {counts[MEDIUM]} medium, {counts[LOW]} low.\n\n")
    at_stake = [(cur, b) for cur, b in sorted(money.items()) if b["over"] or b["repeat"]]
    if at_stake:
        w("## Money at stake\n\n| Currency | Overbilled, charges billed once | Possible repeat charges | "
          "If every repeat is confirmed |\n|---|---|---|---|\n")
        for cur, b in at_stake:
            rep = f"{fmt(b['repeat'])} ({b['repeat_lines']} line{'' if b['repeat_lines'] == 1 else 's'})"
            w(f"| {cur or 'none stated'} | {fmt(b['over'])} | {rep if b['repeat'] else '0.00'} | "
              f"{fmt(b['over'] + b['repeat'])} |\n")
        w("\n*Overbilled, charges billed once*: each line's printed amount above its quantity times the lower of "
          "its own unit price and the contract rate (math errors and rates above the contract), each amount "
          "counted once. *Possible repeat charges*: the full amounts of lines that repeat an earlier charge or sit "
          "on a possible duplicate invoice; they are owed only if each was a separate service, so ask before "
          "paying. A line counts in one column or the other, never both. Amounts in different currencies are "
          "never added together.\n\n")
    else:
        w("No overbilling found in the line amounts that could be checked.\n\n")
    unpriced = sorted({x["check"] for x in f if x["unpriced"]})
    if unpriced:
        n = sum(1 for x in f if x["unpriced"])
        w(f"Not in these figures: {n} finding(s) that could not be priced ({', '.join(unpriced)}).\n\n")
    serious = [x for x in f if x["severity"] in (HIGH, MEDIUM)]
    if serious:
        w("## Findings\n\n| # | Severity | Invoice | Where | Check | Printed | Expected | Difference | What to do |\n"
          "|---|---|---|---|---|---|---|---|---|\n")
        for n, x in enumerate(serious, 1):
            inv = x["inv"]
            w(f"| {n} | {x['severity']} | {md_cell(inv['invoice_number'] or inv['file'])} | {md_cell(x['row'])} | "
              f"{x['check']} | {md_cell(fmt(x['printed']))} | {md_cell(fmt(x['expected']))} | "
              f"{md_cell(fmt(x['difference']))} | {md_cell(x['detail'] + ' ' + ADVICE[x['check']])} |\n")
        w("\n")
    else:
        w("No high or medium findings.\n\n")
    low = [x for x in f if x["severity"] == LOW]
    if low:
        w("## Notes (low)\n\n")
        for x in low:
            w(f"- {md_cell(x['inv']['invoice_number'] or x['inv']['file'])}, {x['row']}: {x['detail']} "
              f"{ADVICE[x['check']]}\n")
        w("\n")
    clean = [i for i in audit.invoices
             if not any(x["inv"] is i and (x["severity"] != LOW or x["check"] in NOT_CHECKED) for x in f)]
    if clean:
        w("Clean (every check ran, no high or medium findings): "
          + ", ".join(i["invoice_number"] or i["file"] for i in clean) + "\n\n")
    if inventory is not None:
        w(f"## Files in {inventory['folder']}\n\n")
        w(f"{len(inventory['found'])} invoice-like file(s) found; {len(audit.invoices)} invoice(s) extracted.\n")
        if inventory["missing"]:
            w("- No extraction (fine only if it is not an invoice): " + ", ".join(inventory["missing"]) + "\n")
        if inventory["unknown"]:
            w("- Extraction names a file that is not in the folder: " + ", ".join(inventory["unknown"]) + "\n")
        if inventory["no_source"]:
            w("- Extraction with no source_file: " + ", ".join(i["json"] for i in inventory["no_source"]) + "\n")
        if not (inventory["missing"] or inventory["unknown"] or inventory["no_source"]):
            w("- Every invoice-like file has an extraction.\n")
        w("\n")
    w("## What was checked\n\n")
    w("- Each line: quantity × unit price against the printed amount, when both are printed; repeated lines.\n"
      "- Each invoice: lines against the subtotal, tax against the printed rate, the total, the balance due, "
      "dates, required fields, and text aimed at an AI.\n")
    w("- Across invoices from one vendor: repeated invoice numbers, same date and total, the same dated charge "
      "twice, changed payment details, changed prices (amounts compared only within one currency).\n")
    if audit.not_compared:
        w("- Not compared with other invoices (no vendor name): "
          + ", ".join(i["invoice_number"] or i["file"] for i in audit.not_compared) + ".\n")
    if audit.card:
        w(f"- Prices and caps against the rate card from {audit.card['file']}, only where the currency, vendor "
          "and unit match.\n")
    else:
        w("- Not checked: prices against a contract (no rate card was given).\n")
    if skipped:
        w("- Skipped, not invoices: " + ", ".join(os.path.basename(s) for s in skipped) + ".\n")
    if ledger_path:
        w(f"\nFull ledger: `{ledger_path}`\n")
    w("\nThis checks arithmetic and consistency between the papers. It does not say whether the work was done "
      "or whether a charge is fair, and it is not accounting, tax or legal advice. Confirm each high finding "
      "against the original invoice before you act on it.\n")
    return out.getvalue()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("inputs", nargs="+", help="invoice JSON files, or folders of them")
    ap.add_argument("--rates", help="rate card JSON (templates/rate-card.schema.json) from the contract or SOW")
    ap.add_argument("--out", help="folder for audit-ledger.csv and audit-summary.md (default: invoice-audit/ "
                                  "beside the first input)")
    ap.add_argument("--as-of", help="the audit date, YYYY-MM-DD (default: today)")
    ap.add_argument("--sources", help="the folder the invoices came from; the summary lists invoice files there "
                                      "with no extraction")
    args = ap.parse_args(argv)
    first = args.inputs[0]
    out_dir = args.out or os.path.join(first if os.path.isdir(first) else os.path.dirname(first) or ".",
                                       "invoice-audit")
    ledger_path = os.path.join(out_dir, "audit-ledger.csv")
    try:
        as_of = day(args.as_of, "--as-of") if args.as_of else None
        invoices, skipped = load_invoices(args.inputs)
        if not invoices:
            raise InputError("no invoice JSON found (each invoice needs a line_items list)")
        card = load_rates(args.rates) if args.rates else None
        inventory = take_inventory(args.sources, invoices) if args.sources else None
        audit = Audit(invoices, card, as_of).run()
        rows = ledger_rows(audit)
        text = summary(audit, skipped, ledger_path, inventory)
    except InputError as e:
        print(f"audit_invoices: {e}", file=sys.stderr)
        return 2
    except (InvalidOperation, ArithmeticError) as e:  # bounded inputs should never get here
        print(f"audit_invoices: a number is outside what this audit can compute ({e!r}); check the extraction's "
              "amounts and quantities", file=sys.stderr)
        return 2
    try:
        os.makedirs(out_dir, exist_ok=True)
        write_csv(rows, ledger_path)
        with open(os.path.join(out_dir, "audit-summary.md"), "w", encoding="utf-8") as f:
            f.write(text)
    except OSError as e:
        print(f"audit_invoices: could not write the report to {out_dir}: {e.strerror or e}. The extractions are "
              "fine; choose another --out folder.", file=sys.stderr)
        return 3
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
