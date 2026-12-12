# Business intake

Ask only for business details needed for the draft. Reuse confirmed answers and leave any other fields blank. Keep personal details on the website.

- Start with `state` and `entityType` (`llc` or `nonprofit`).
- Include `proposedName` and a short `businessActivity` if supplied. A proposed name does not establish availability.
- For an industry code, send only the activity to `formation.lookup_naics` as `businessDescription`. Present the relevant candidates. Include `naicsCode` only after the user confirms it.
- For an LLC, include `management` if known (`member_managed` or `manager_managed`). For a nonprofit, use the founder's words in `nonprofitPurpose`.

Call `formation.handoff` with the confirmed business fields. Share its returned private link unchanged and explain what remains to complete on Corpus. A revised draft needs a new call with all confirmed fields. If validation fails, correct the indicated field or leave it out if optional. Never invent missing answers or construct a link yourself.
