# TrajCert | Final surgical campaign and scientific freeze, 12 December 2026

**Ready for author humanization. Journal declarations pending before submission.** [Manuscript](paper/main.pdf) · [Source](paper/main.tex) · [Bibliography](paper/references.bib) · state in [MANUSCRIPT_CAMPAIGN_STATE.json](MANUSCRIPT_CAMPAIGN_STATE.json), key `final_campaign`. Nothing was committed or submitted. HEAD `8c25990` still holds both earlier manuscripts.

## What changed

- **One manuscript.** The EJS version moved to `paper/main.tex` with `sections/`, `figures/`, `template/` (official IMS class, unmodified) and a `latexmkrc`. Text of the migrated PDF was identical to the original before any scientific edit. `paper/ejs/`, the old 20-page manuscript, the combined version, highlights, the old archive, five old tables, three old figures and two obsolete scripts are gone.
- **Mathematics.** All theorems and propositions were re-derived. No error found. Two statements tightened: Proposition 4.1 now requires a compatible budget in the strict-gain claim, and the proof of Proposition 6.2 states the case where the support already settles the decision. Theorem 5.1 states existence of a valid power-one benchmark rule and does not claim power one for the implemented procedure. A Monte Carlo test of both direct checks (9,620 rectangles) found no violation. Every numerical example in Sections 3, 4 and 7.1 was recomputed.
- **Novelty.** The November preprint by Skiredj et al. treats a different model: a product target behind an unobserved gate, priced adaptive sampling, accuracy rather than threshold decisions. It shares general principles (identified interval, boundary indistinguishability, a KL cost game). It has no nested records, no information cap and no timing window. Cited with Ramdas (2026), which gives the general power-one and compact-null theory, and Wang (2026), the same exponent structure for off-policy certification. All three are unreviewed arXiv versions. No equivalent result was found. A new paragraph in Section 7.2 gives deterministic information rates for the strong contrast and the implied lower bounds on expected cases.
- **Introduction.** A four-item contribution list now sits after the opening, with the existing paragraph trimmed to avoid repetition.
- **Reproducibility.** `873c0de` holds code identical to `eeb5afa` and results identical to `ce8d86d`; the availability statement now says so. The new rate calculation needs a committed revision before it can be cited.
- **Figures and layout.** Figure 1 groups population identification and sequential inference. Figure 3 gains floor markers in panel (a) and a y label. Figure 4 is taller. Tables 2 and 3 no longer occupy a near-empty float page. The last page still carries two references and the PDF is now 25 pages.

## Verification

| Item | Result |
|---|---|
| Compilation | 25 pages, 0 warnings, clean-copy rebuild identical text and bbl |
| Citations | 24 entries (23 publications, 1 dataset), all used, none missing |
| Recent | 18 of 23 publications (14 published, 4 preprints) in 2022–2026; 5 older, each justified in the state |
| Metadata | 16 DOIs against Crossref, 3 PMLR pages, 4 arXiv pages, Zenodo record. Jiang, Wei and Kocaoglu already carries the correct title |
| Local literature | `paper/references_pdf`: 22 PDFs and 1 NIH full-text XML, validated, renamed, ignored by Git |
| Access exceptions | Publisher PDFs for the Canadian Journal of Statistics article, Safe testing, Waudby-Smith, Shardell and the Project Euclid items sit behind bot challenges; legitimate repository versions kept, no bypass |
| Removed literature | `literature/` (old audit files, metadata, text derivatives, duplicate PDFs) |
| Power study | 0/100, 100/100, 100/100, 99/100 at 7%; 96 at the endpoint at 9%; matched control 94, 28, 0, 0 |
| HITL-IoT | 10,227 reviewed, 279/1,645 and 1,073/17,532, 1,001 decision differences reproduced from the CSV |
| Reviewer review | Re-read in full; no concern open; three suggested references still omitted with reasons |

## Blockers and limits

- imstat.org served a proof-of-work page to automated fetchers. EJS requirements and any November 2026 IMS policy on AI assistance could not be read and were not bypassed. The earlier check recorded that the official sample asks for a declaration. The author and co-authors must read the live policy and add any mandatory declaration, acknowledgments, funding and conflict statements truthfully. None was added.
- Visual inspection covered pages 1–2, 5–12, 17–18 and 21–22 at 100 dpi and the rest in contact sheets.
- Freeze: PDF SHA-256 `a7cbcc3b90772345f3767d081d14524db99e2b8157adae465396f89d435d4c6d`, source `1765b345cb1f4eef115d5f27c5743149fef5d456eab64d942d8ef901b16e0210`. Rebuild with `cd paper && SOURCE_DATE_EPOCH=1797103417 FORCE_SOURCE_DATE=1 latexmk -pdf main.tex`.
