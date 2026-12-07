# Clause checklist
<!-- generated from skills/contract-auditor/references/clause-checklist.md — edit there -->

Load once per audit. Every severity is from the side of the person you are
helping (usually the party that pays). "They" below is the other party.

## 1. Auto-renewal and cancellation window

| Look for | Severity |
|---|---|
| Renews automatically and notice is due 60 days or more before the term ends | High |
| Notice must go by a specific method (certified mail, a named address, a portal) on top of a long window | raise one level |
| Renews for a term longer than the first one (one-year term renewing for three) | High |
| Renewal price is "then-current", "list price" or uncapped | High (also a fee finding) |
| Auto-renewal with a 30-day window or less, any written notice | Low |
| No auto-renewal | no finding |

Give the notice deadline as a date only when the scan worked one out and you
checked each line it used (effective date, first term, any end date, notice
period) against the contract; then tell the person to put it on a calendar.
Business days, a notice window ("no earlier than … and no later than …"), an
initial term that differs from the renewal term, or two readings of any of
these: give no date. Write "Not worked out: check §x" and say which wording
needs a person or a lawyer to count. Never count days in your head.

Balanced looks like: renews only by agreement, or auto-renews with 30 days'
notice by email, and a renewal price increase is capped.

## 2. Limitation of liability

| Look for | Severity |
|---|---|
| The person's liability is unlimited ("not subject to any limitation or cap") while theirs is capped | High |
| No limitation of liability at all, for anyone | Medium (High if the person handles their data or could cause large losses) |
| Their cap is tiny (one month of fees, a fixed small amount) for a service handling the person's data or operations | High |
| Mutual cap at 12 months of fees, with carve-outs for confidentiality, data breach, indemnity and willful misconduct | no finding |
| Exclusion of consequential damages that protects only them | Medium |
| Exclusion of consequential damages that is mutual | no finding |

Read the cap and the carve-outs together: a carve-out for "indemnification
obligations" plus a one-sided indemnity can make only the person's side
unlimited.

## 3. Indemnification

| Look for | Severity |
|---|---|
| Only the person indemnifies, for "any and all claims arising out of or relating to this Agreement" | High |
| They do not indemnify for IP infringement by their own product or work | Medium |
| Indemnity covers the indemnified party's own negligence | High |
| Mutual indemnity, each for its own breach, negligence and IP | no finding |

## 4. Intellectual property and ownership

| Look for | Severity |
|---|---|
| Work the person pays for (deliverables, code, designs, reports) is owned by them | High |
| The person "hereby assigns" its own data, feedback, analyses or derivative works to them | High |
| The person's license to the deliverables ends with the agreement | High (they lose what they paid for) |
| They may use the person's data to train models or for other customers | High |
| Freelancer/contractor contract: everything transfers before payment, no portfolio right | Medium (from the freelancer's side) |
| They keep their pre-existing tools, and the person owns the custom deliverables on payment | no finding |

Balanced looks like: each side keeps what it brought; custom deliverables
transfer to the payer on payment; the vendor gets a license to its own reusable
tools; the payer's data stays the payer's.

## 5. Fees, payment terms and escalators

| Look for | Severity |
|---|---|
| They may raise prices at any time, or to "then-current" rates, with no cap | High |
| Annual increase tied to CPI or a fixed percentage above 5% | Medium |
| Annual increase capped at 3–5% with notice | Low |
| Payment due on receipt or in under 15 days | Medium |
| Fees non-refundable even if they terminate or fail to perform | Medium |
| Late interest above 1.5% a month, or late fees with no grace period | Medium |
| Late interest of 1% a month, or "the lesser of ... or the legal maximum" | Low |
| Minimum commitments, true-ups, overage rates not in the price table | Medium |
| No right to dispute an invoice in good faith | Low |

## 6. Termination rights

| Look for | Severity |
|---|---|
| They may terminate for convenience; the person may not | High |
| Neither side may terminate for convenience (only for breach) | Medium |
| Early termination fee equal to the rest of the term | High |
| No right to get data back (export) on termination | Medium (High for a system of record) |
| Cure period of 30 days, mutual | no finding |

## 7. One-sided changes

| Look for | Severity |
|---|---|
| They may change the terms, policies or prices "from time to time" or by posting online | High |
| Terms incorporated by a URL they control | Medium |
| "Sole discretion" decisions that affect the person's money or data | Medium |

## 8. Everything else

| Area | Finding when | Severity |
|---|---|---|
| Confidentiality | missing, or only the person is bound | Medium |
| Data security | they hold the person's data and promise no safeguards or breach notice | Medium (High for personal or financial data) |
| Warranties | everything "as is" with no performance warranty for paid services | Medium |
| Disputes | mandatory arbitration far away, class-action waiver, jury waiver that is one-way | Low to Medium |
| Assignment | they may assign freely, the person may not | Low |
| Non-solicit / non-compete | binds the person for more than 12 months, or bars hiring anyone who applies on their own | Medium |
| Auto-generated obligations | "Customer shall ensure", "best efforts" without limits | Low |
| Ambiguity | a duty with no deadline, no measure, or an undefined term that controls money | Low (Medium if it controls price or term) |

## Protections a commercial agreement usually has

If one is missing, it is a finding with this severity. The summary lists it
under "Missing protections" with the severity, and the bottom line counts it.

| Missing protection | Severity |
|---|---|
| A cap on liability that covers both sides | Medium (High if the person handles their data or could cause large losses) |
| Termination for breach with a cure period, and a way out at renewal | Medium |
| Confidentiality for both sides | Medium |
| Who owns the deliverables the person pays for | Medium |
| That the person's own data stays theirs | Medium |
| A warranty that paid work meets a standard | Medium |
| Payment terms and a way to dispute an invoice | Low |
| Governing law and where disputes are heard | Low |
| For a vendor holding data: security duties and breach notice | Medium (High for personal or financial data) |
| For a vendor holding data: data return or deletion at the end | Medium (High for a system of record) |

## By contract type

- **NDA**: one-way when both sides share; a term over 5 years for ordinary
  business information; no exclusions for public or independently developed
  information; a non-solicit or non-compete hidden inside; residuals clause.
- **SaaS / subscription**: auto-renewal and price on renewal; terms changed by
  URL; uptime promise with no credit; data export on termination; use of data
  to train models; suspension "at any time".
- **Master services agreement / SOW**: deliverables ownership; acceptance
  criteria and deemed acceptance after a few days; change orders priced in
  advance; hour caps; who pays expenses.
- **Freelance / client contract (from the freelancer's side)**: payment
  timing and kill fee; ownership passing only on full payment; portfolio rights;
  unlimited revisions; liability above the fee.
