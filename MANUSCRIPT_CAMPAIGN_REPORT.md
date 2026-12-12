# TrajCert | Final surgical campaign and scientific freeze, 12 December 2026

**Ready for author humanization. Journal declarations pending before submission.** [Manuscript](paper/main.pdf) · [Source](paper/main.tex) · [Bibliography](paper/references.bib) · state in [MANUSCRIPT_CAMPAIGN_STATE.json](MANUSCRIPT_CAMPAIGN_STATE.json), key `final_campaign`. Nothing was submitted. Commit `f36b922` holds the consolidation; `8c25990` still holds both earlier manuscripts.

## What changed

- **One manuscript.** The EJS version moved to `paper/main.tex` with `sections/`, `figures/`, `template/` (official IMS class, unmodified) and a `latexmkrc`. Text of the migrated PDF was identical to the original before any scientific edit. `paper/ejs/`, the old 20-page manuscript, the combined version, highlights, the old archive, five old tables, three old figures and two obsolete scripts are gone.
- **Mathematics.** All theorems and propositions were re-derived. No error found. Two statements tightened: Proposition 4.1 now requires a compatible budget in the strict-gain claim, and the proof of Proposition 6.2 states the case where the support already settles the decision. Theorem 5.1 states existence of a valid power-one benchmark rule and does not claim power one for the implemented procedure. A Monte Carlo test of both direct checks (9,620 rectangles) found no violation. Every numerical example in Sections 3, 4 and 7.1 was recomputed.
- **Novelty.** The November preprint by Skiredj et al. treats a different model: a product target behind an unobserved gate, priced adaptive sampling, accuracy rather than threshold decisions. It shares general principles (identified interval, boundary indistinguishability, a KL cost game). It has no nested records, no information cap and no timing window. Cited with Ramdas (2026), which gives the general power-one and compact-null theory, and Wang (2026), the same exponent structure for off-policy certification. All three are unreviewed arXiv versions. No equivalent result was found. A new paragraph in Section 7.2 gives deterministic information rates for the strong contrast and the implied lower bounds on expected cases.
- **Introduction.** A four-item contribution list now sits after the opening, with the existing paragraph trimmed to avoid repetition.
- **Reproducibility.** `873c0de` holds code identical to `eeb5afa` and results identical to `ce8d86d`; the availability statement now says so. The rate calculation is committed at `050e531` and cited in the availability statement.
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
- Freeze: see the final surgical pass below. Rebuild with `cd paper && SOURCE_DATE_EPOCH=1797103417 FORCE_SOURCE_DATE=1 latexmk -pdf main.tex`.

## Final surgical pass (second freeze)

- **Abstract and contribution 4** reworded as requested: the information cap is an assumption, and the direct checks can establish certification rather than decide every threshold.
- **Information rates (Theorem 5.3 illustration).** For a fixed risk level the divergence minimization is convex, since the cap bounds the label's conditional entropy given the record from below and the risk constraint is linear. The search over risk levels is one-dimensional (grid of 241 points on [β, .60] plus refinement). A new structured solver matches the earlier multistart values to 3e-14 in all eight cases, with the minimizer at β in every positive-rate case. Global optimality over risk levels is not proved, so §7.2 now calls the rates numerical estimates. The sentence comparing simulated times with the bounds is gone; the text says the bounds are not compared with censored finite-horizon times. Values are unchanged: .00083, .01035, .01434, .01536 and 3,614, 289, 209, 195 (β=.09); 1,141, 525, 458 (β=.07).
- **Jiang, Wei and Kocaoglu title.** The correct title "Approximate Causal Effect Identification under Weak Confounding" appears in `references.bib`, `main.bbl` and the compiled PDF, and in every revision since `a1d18e3`. No revision ever held "Identifiability", and the retired `paper/main.pdf` did not cite the paper. A rebuild after deleting the auxiliary, bbl and blg files reproduces the correct title, so no stale artifact was found.
- **References.** 24 entries, 24 cited, none unused or missing. All 22 PDFs match their cited titles and authors (exceptions: the Grünwald and Waudby-Smith title and author checks were made by hand, and Daly-Grafstein is the repository version under its earlier title). The Agrawal file was renamed to its cited year. arXiv metadata for Ramdas, Skiredj, Wang and Agrawal was rechecked. The dataset is cited, not downloaded.
- **Code availability.** Visible repository URL added; information-rate script cited at `050e531`.
- **Pagination.** Accepted at 25 pages (last page holds references 19–22). No class, margin, font or spacing change.
- **Regression.** Diff against `f36b922` touches four lines in three sections plus the rebuilt PDF. Clean build: 25 pages, 0 warnings. Pages inspected after the build: contact sheets of all 25, plus 100 dpi views of pages 17 and 20.
- **Policy.** imstat.org still serves a challenge page, so the live EJS/IMS policy remains unread. Unchanged blocker.
- **Freeze.** PDF `ea4fc939737d5f29e92fd014533ca6a044ce1470d2e4fc027b71826eecef871f`, source `f457e008fb733bb1583d8e3f2c418f034adb70e92149782ab5ef25aaafa5a5f4`, bibliography `6436fcf6185fe3d7d8d69270984855f4b6969c0f13a6f17fbe7d13e6126e8333`, bbl `4c5de80c255ceccf2898902f6cffa3c3741122118dcc2f01bebc3d187f23dfa8`. Section and script hashes are in the state file under `final_campaign.freeze`.
