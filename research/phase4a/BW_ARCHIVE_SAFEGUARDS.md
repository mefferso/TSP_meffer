# Baker–Wurgler Sentiment Archive — Licensing, Vintage-Retention and Quarantine Safeguards

**Author:** Captain Tornado (independent lane) · **Date:** December 16, 2026
**Status:** Safeguards specification only. **Nothing has been downloaded under this document**, and archiving does not begin until the lead approves this specification and Dom confirms the licensing posture (§2). This document exists because the X2 experiment (Expanded Framework) depends on a data file whose vintages are unrecoverable once superseded — the next annual release overwrites history that cannot be re-obtained.

## 1. The asset and the risk

- **Asset:** the Baker–Wurgler investor sentiment workbook published by Jeffrey Wurgler (NYU Stern), monthly index from July 1965, raw and orthogonalized variants.
- **Vintage behaviour:** the file is re-issued roughly annually (observed releases cluster in the spring, covering data through the prior December), and **each release re-estimates the entire history** — principal-component loadings, standardization, and the macro-orthogonalization regressions are re-run, so previously published values change. There are no per-month release dates and no official archive of superseded vintages.
- **Risk addressed:** without deliberate retention, the program will (a) lose the ability to do honest point-in-time X2 work in the future, and (b) be unable to demonstrate, later, which values it actually held at a given date.

## 2. Licensing posture

- The file is published by the author for research use; **no explicit license** (no Creative Commons or equivalent grant) accompanies it, unlike the EPU project's CC BY 4.0. Absent an explicit license, the conservative posture applies:
  - **Private research retention only.** Store the file as received, for this project's internal use.
  - **No redistribution:** never commit the file, its values, extracts, or reconstructable subsets to the (public) repository, in any branch, at any size. Derived aggregates may be published only as the X2 preregistration eventually specifies, with attribution to Baker & Wurgler and the source page.
  - **Attribution** in every internal and published reference: Baker & Wurgler (2006, 2007); data via Jeffrey Wurgler's NYU Stern page.
  - **Dom to confirm** this posture (his lane owns source rulings) and whether author notification/courtesy email is warranted before systematic archiving begins. If Dom rules the posture insufficient, archiving does not start.

## 3. Vintage-retention procedure (when activated)

1. **Mechanical acquisition only.** A scripted download (no manual browsing of values) writes the file directly to the archive location. The operator records: UTC timestamp, source URL, byte size, and SHA-256 of the received file. Nothing else is computed — no row counts, no date-range extraction, no descriptive statistics (see §4 for why).
2. **Write-once storage, outside the repository.** Archive root: a non-git directory (`~/workspace/tsp-archive/bw-sentiment/` or successor designated by the lead), one subdirectory per vintage named by acquisition date (`YYYY-MM-DD/`), file stored under its original name, permissions read-only after hashing. Superseded vintages are never overwritten, renamed, or deleted.
3. **Manifest.** An append-only `MANIFEST.md` beside the archive records per vintage: acquisition timestamp, URL, byte size, SHA-256, the acquiring agent, and the release's self-declared coverage *as stated on the author's download page* (page text, not file contents). The manifest — metadata only, no data values — may be committed to the repository.
4. **Integrity re-check.** At each new vintage's arrival, re-hash all prior vintages and record the check in the manifest. A hash mismatch halts all use pending review.
5. **Access log.** Any later opening of an archived file (which will happen only under an approved X2 preregistration) is appended to the manifest with date, purpose, and the preregistration's commit hash.

## 4. Quarantine safeguards (the file contains prohibited observations)

The current vintage's history extends past December 2021 — i.e., it contains values dated inside the program's **2022+ quarantine**. Archiving must therefore be possible **without inspecting or evaluating any observation**, quarantined or otherwise:

- **No parsing at acquisition.** The §3 procedure touches bytes, not values: download → hash → store → log metadata. File-format inspection, opening in a spreadsheet application, or "just checking the columns" are all prohibited at this stage — each would expose quarantined observations to an evaluator.
- **No coverage inference from contents.** The manifest records coverage only as the author's page states it, never from reading the file's first/last rows.
- **Separation of custody and analysis.** The agent that archives a vintage does not, in the same task, perform any evaluation involving sentiment data. Future X2 evaluation must slice strictly pre-2022 observations under its preregistration's availability rule (framework: a month's value usable no earlier than June 30 of the following year), with the slicing code reviewed before it runs against the archive — the same fail-closed pattern the program already uses for NAV data.
- **Quarantine breach protocol.** If any quarantined observation is nonetheless viewed or computed on, the event is disclosed to the lead the same day, the affected work product is quarantined, and the incident is recorded in the manifest. (This mirrors the disclosure standard applied to the Phase 1 literature-review incident.)
- **No prospective activation.** Archiving is retention, not forecasting: no registry entries, no signal computation, no "preliminary looks." The archive's existence creates no exception to the rule that X2 begins only at its preregistration.

## 5. What activation requires

1. Lead approval of this specification. 2. Dom's licensing confirmation (§2). 3. A named archive root. On activation, the first acquisition follows §3–§4 exactly, and the manifest's first entry is the deliverable that proves it.
