# TrajCert · Phase 5 submission assessment
14 December 2026 · Journal of Reliable Intelligent Environments

## A. Manuscript summary
The authoritative sources are /home/naslouby/Projects/TrajCert/paper/main.tex and its recursive inputs. The authoritative compiled manuscript is /home/naslouby/Projects/TrajCert/paper/main.pdf. This assessment concerns local manuscript commit e4741155292a1a1930cb26b9ae64f99522428ef7 on paper. It supersedes the older JRIE and EJS snapshots. The [complete input and delivery list](../verification/submission_inventory.sha256) is relative to paper.

| Metric | Incoming 2864f90 | Revised e474115 |
|---|---:|---:|
| Pages, two columns | 26 | 26 |
| Main figures | 4 | 4 |
| Main and appendix tables | 2 + 2 | 2 + 2 |
| Numbered references and inline preprints | 38 + 4 | 38 + 4 |
| TeXcount text words | 11,881 | 11,872 |
| Abstract words and keywords | 248 / 6 | 229 / 6 |
| Numbered equations | 8 | 8 |
| Build | Existing PDF, clean log apart from underfull boxes | Clean rebuild and isolated rebuild passed |

## B. Scientific integrity
**Critical.** A01 fixed in §1. Positive closure probabilities alone do not imply a representative resolved rate. Independence suffices when resolution has positive probability.

**Major.** §§3–5 now state the known-denominator and enrollment conditions, handle coarse saturation without assuming a root, and require full categorical support for the equality characterization. Theorem 5.3 gives the lower bound for valid rules with power one and the matching expected-time limit for the theoretical first crossing. The coordinatewise monitor has a separate time-uniform guarantee. Its convergence result is conditional on coverage, exact arithmetic and continued looks. The revised text distinguishes estimated KL costs from observed times. The historical summary and missing run outputs are identified. The binary endpoint attribution, budget premise, data statement and generative disclosure were corrected. See [proof review](../audits/mathematical_integrity.md) and [first adversarial review](../audits/adversarial_review_01.md).

**Moderate and minor.** The operational table now appears in §3. The discussion separates identification, sampling and computation. Section 6.3 explains the reduced search, retained upper bound and arithmetic fallback. Section 8.1 distinguishes detected incompatibility from an inconclusive comparison. The [independent review](../audits/adversarial_review_02.md) raised these last two precision points. Both are closed. No critical or major manuscript-resolvable defect remains in the checks performed.

## C. Previous review resolution
The [individual matrix](../audits/previous_review_matrix.csv) is part of this report. It gives the page, original issue, initial and final status, location, supporting evidence and action for each of 71 items, including R01–20, supplementary recommendations, the three priority concerns and submission priorities. Fifty-five are fully resolved and fourteen superseded by stronger corrections. R13 and P6 are partially resolved for the same reason. The main campaign has a verified revision, but later individual outputs and every producing revision cannot be reconstructed. The manuscript states this limitation. See [A01–15 and historical reconciliation](../audits/scientific_integrity.md) for the recent audits.

## D. Contribution improvements
The binary completion explains sharpness. A common externally justified total cap turns observable timing heterogeneity into a constant profile shift. The population frontier includes equality. The strict sequential switch U_F < β ≤ U_C distinguishes power at most δ from attainable power one without another label, a later deadline or retraining. The KL lift criterion identifies when refinement preserves optimal first-order cost. Direct bounds test a fixed limit and a conservative search can enclose a full sensitivity curve. Numerical termination need not establish closeness to the optimum.

At the 7% limit the selected contrast gave 0, 100, 100 and 99 certifications in 100 streams by 50,000 at one, two, four and eight bands. At 9% the matched control gave 94, 28, 0 and 0. These results illustrate the boundary and the cost of estimating extra categories. The reviewed-cohort replay illustrates sensitivity to assumptions about missing labels. The synthetic transfer comparison shows why a federated detector still needs local verification evidence. It provides no empirical federation-wide or prospective guarantee.

## E. Publication compliance
The [requirement matrix](../audits/jrie_compliance.md) incorporates the live journal instructions, editorial and ethics policies and checklist, with dispositions J01–J21. The manuscript meets the checked structure, length, abstract, keyword, citation and exhibit requirements. Population assurance is explainable from the evidence and assumptions. Editors may still expect a different kind of explanation for ML submissions. No individual alert explanations are claimed. Keep the linked PDF assets with the source. Fig3.pdf and Fig4.pdf here are byte-identical, numbered delivery copies. The first two figures are native TikZ. No license selected and nothing submitted.

## F. Reproducibility and references
The [numerical review](../audits/numerical_integrity.md) and [location index](../audits/numerical_traceability.csv) extend the [562-entry ledger](../../numerical_claims_audit.csv). There were 400 exact field matches, 106 arithmetic checks, 49 rounded matches, two analytical confirmations and five omitted details. These counts include inputs and historical transcriptions. The four- and five-digit estimates do not certify optimization. N0516–17 and N0537–39 remain absent. N0536 and N0540 have independent mathematical support. The 24-setting comparison is supported at aggregate level only. The 120-vector and six selected projection comparisons have report-level support. The older evidence ZIP is stale. The current reporting tree, 116 verified artifact pairs and recorded main-run commit provide the stronger provenance.

Main and stress designs comprise 3,200 and 3,500 condition-level evaluations respectively. Histories recur. Of 32 main conditions, 29 satisfy the cap, 20 of those have a population certificate and 15 of those meet the lower confidence limit criterion. Two stress intersections became empty. No stress certificate was issued. Such diagnostics do not prove universal validity. The 10,227 reviewed records contain 279 classifier disagreements. Supplied labels and delay proxies limit interpretation. Neither the 72 overlapping replays nor the compatible subsets of 218 substitutions and 237 pooled comparisons represent independent deployment trials.

The [reference review](../audits/bibliography.md) and [citation ledger](../audits/bibliography_audit.csv) cover all 42 identities and 49 citation occurrences. The 41 local reading files include preprints and two Tsiatis excerpts. Osei-Wusu was checked through the publisher abstract. Those two complete works were access-limited. No successor was found for the four inline preprints. No article or dataset was silently substituted.

## G. Regression and visual verification
The [73 source changes](../corrections/correction_manifest.json) reproduce the complete source diff. The master, appendix, discussion, identification, inference, introduction, limits, related_work, results and threshold sources changed together with the compiled PDF. Other changes reside solely in the Phase 5 records. [Regression review](../audits/regression_audit.md), [build verification](../verification/compilation.md), [26-page visual check](../verification/visual_audit.md) and [protected-file reconciliation](../verification/protected_files_verification.md) passed. There are 73 underfull box diagnostics and no visible clipping, overfull boxes or unresolved references. The sole mismatch in a superseded inventory was a pre-existing ignore rule. No experimental code, tests, datasets, configurations, graphics, outputs or results changed. No experiments ran.

## H. Outstanding author actions
See [author checklist](outstanding_author_actions.md). Confirm the authors' roles and approvals, affiliations, identifiers, declarations, generative assistance history, secondary-use ethics and consent, and data access scope. Complete the submission-interface fields. Neither new experiments nor a new public release are assumed.

## I. Final decision
**CONDITIONAL READINESS — AUTHOR ACTION REQUIRED**

The manuscript and evidence checks support proceeding once the authors resolve the declaration, approval and secondary-data questions. Historical gaps limit the claims that may be made about reproducibility. The paper retains that qualification. Editorial suitability and acceptance remain for the journal to decide.
