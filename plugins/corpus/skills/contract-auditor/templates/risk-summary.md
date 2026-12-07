# Contract risk summary: {contract file name}
<!-- generated from skills/contract-auditor/templates/risk-summary.md — edit there -->

**Reviewed for:** {the party the person is, e.g. Customer (Copperleaf Studio LLC)}
**Other party:** {name}
**Reviewed on:** {YYYY-MM-DD}, {"on this computer, with a local model; the contract was not sent anywhere." when the model runs on this computer, or "with <model>, a hosted model: the contract's text went to <provider>; nothing else was sent." when it does not}

**Bottom line:** {High count} high, {Medium count} medium, {Low count} low, counting the findings table and the missing protections.
{One or two plain sentences naming the biggest risks. No verdict on whether to sign.}

**Dates to act on:** {only dates you checked line by line, e.g. "Notice to stop renewal is due by 2027-06-02 (90 days before the term ends 2027-08-31), by certified mail." Otherwise "Not worked out: check §x", or "None found."}

## Findings

| # | Severity | Area | Clause (exact quote, with line) | What it means for you | Suggested redline |
|---|---|---|---|---|---|
| 1 | High | {area} | "{exact words}" (L{n}, §{x}) | {plain English, one or two sentences} | {one or two sentences, or "No change proposed: <reason>" for a Low finding} |

List High first, then Medium, then Low. One row per problem. A quote you cut
short ends in "[…]".

## Missing protections

List High first, then Medium, then Low.

- **{Severity}.** {Protection}: not found. Searched the text of {file} for '{word}', '{word}', '{word}'. {Why it matters, one sentence.} {Suggested clause, or "No change proposed: <reason>".}

## Questions to ask the other party

1. {A short, specific question tied to a finding.}

## How this was done

A script scanned the contract for clause types on this computer. Each passage
it pointed to was read in full and compared with a checklist; the script's
matches were leads, not conclusions. Every quote above was copied from the
contract, and each missing protection names the words searched for. Areas with
nothing worth flagging: {list}.

> This is an automated first read, not legal advice, and it was not prepared by
> a lawyer. It can miss things, and whether a clause can be enforced depends on
> the law where you are. Before signing anything that matters, have a lawyer
> review the clauses flagged here.
