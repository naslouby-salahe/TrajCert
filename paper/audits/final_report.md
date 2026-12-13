# TrajCert revision report · 13 December 2026

**Manuscript campaign complete. Author confirmation pending before submission.** No submission, correspondence, waiver application, commit or push occurred.

## Article and contribution

Original, 25 pages — TrajCert: When does resolution timing enable risk certification under informative missingness?

Final, 18 pages — TrajCert: Sequential Risk Certification for IoT Intrusion Detection under Informative Missingness

Running title — Risk Certification for IoT Intrusion Detection

The article asks what a security team can certify after fixing its detector and decision threshold. Timing can exclude high risks under a common, defensible information cap. The strict sequential boundary explains when further endpoint observations cannot substitute for better records. The doctoral connection is post-deployment assurance of collaborative malware detection. A model can be shared while the evidence for a local risk limit depends on how each site verifies decisions.

Rewrote front matter, motivation, contribution summary, related work, replay explanation, implications and conclusion. Moved the synthetic locality control from A.2 to 7.5. Section 7.4 distinguishes classifier disagreement, human decisions and the supplied reference. Clarified the case denominator, monitoring assumptions and numerical withholding in Sections 3–6. Kept the mathematical arguments, synthetic protocols, diagnostics and results. Corrected wording around the archived scripts, plotting scale, count gates and power subset. The appendix preserves simulation designs, short tests and computational diagnostics. See scientific_positioning.md, evidence.md and compliance.md for decisions and the four reviewer perspectives.

## Bibliography and reading library

24 original entries became 29 numbered entries. Kept 20 original records with verified metadata. No published replacement found requiring a metadata update. Moved four unaccepted or unconfirmed preprints by Agrawal et al., Ramdas, Wang and Skiredj et al. to linked text in Section 2.5 to comply with the journal's published-or-accepted rule. The comparisons and local versions remain available. Check for acceptance again at submission.

Nine additions cover security operations (Yang et al.), label delay (Botacin and Gomes), label noise (Alotaibi et al.), federated intrusion and malware detection (Holubenko et al., Ciaramella et al., Oladele et al.), trust (Li et al.), label-free monitoring (Ahmed et al.) and excess-risk monitoring (Zhang et al.). Two are IJIS articles. Two include current board or section-editor authors, Mercaldo and Meng, with one paper in both groups. The 2024–2026 period accounts for 18 publications plus the dataset, including 10 publications in 2026, by issue or proceedings year.

All 29 keys are cited, resolved, unique and matched to published records or the Zenodo deposit. The local library holds 31 PDFs and one full-text XML, including the four working papers. No cited scholarly work lacks a reading copy. Some copies are author versions or preprints rather than typeset articles. The dataset remains separate. See original_refs.md and original_refs.json for the initial 24, security_references.md and security_manifest.json for discovery, rejected leads, new sources, supporting passages and provenance. Do not distribute the library with the paper.

## Evidence preservation

Both integrity audits passed. Preserved equations, statements, assumptions, proofs, algorithms, configurations, numerical findings, intervals, negative results and table contents. Both plot hashes match, as do the diagram contents. No research implementation, tests, datasets, experimental outputs or files outside paper were modified by this work. No experiments or metric calculations were run. The original checkout was clean at 576cd1aa03c1a2e6e3e66c0222fe2bf16f826f71. No unrelated modifications required reconciliation. See scientific_integrity_audit.md, the two manifests, research.sha256, precheck.txt and finalcheck.txt. Evidence checks use archived rows and preserved source where no separate output was available, including the script-based numerical benchmarks.

## Journal and production

Target — Springer Nature's [International Journal of Information Security](https://link.springer.com/journal/10207), Regular Contribution. Followed the [journal instructions](https://link.springer.com/journal/10207/submission-guidelines) and their [Springer package](https://media.springer.com/full/springer-instructions-for-authors-assets/zip/1633537_svjour3-Latex-package.zip). SVJour3 3.3, twocolumn, section-based common theorem numbering, alphabetical numeric spmpsci, square citations, full DOI links. Single-blind, named authors, 172-word abstract and six keywords. Sources and checksums are in journal_requirements.md.

TeX Live and BibTeX passed, with 29 resolved references, no undefined cross-references or overflows. One harmless underfull line remains in Theorem 6.1. All pages inspected in three passes of 18 pages each, with corrections and final confirmation in visual_audit.md. See ../README.md for build and upload guidance.

[Current open-access APC](https://link.springer.com/journal/10207/how-to-publish-with-us) is £2,690, US$3,690 or €2,990, plus applicable taxes, subject to the rate at acceptance. The [country policy](https://www.springernature.com/gp/open-science/policies/journal-policies/apc-waiver-countries) lists Morocco for a 50% discount based on the corresponding author's location. Request at submission. No automatic full waiver. Financial-need requests are discretionary and also due at submission. See journal_requirements.md for the pilot and source checks.

### Author decisions before submission

1. Confirm Salaheddine Naslouby as corresponding author. The original identifies emails but no corresponding role. This provisional choice follows the first author and the same team's FABRID-IDS designation. Confirm contact details, affiliations, author order, ORCIDs, contributions and approvals.
2. Supply verified funding and competing-interest declarations, including any relevant institutional support. Confirm permissions, ethics review and consent applicability to the secondary data, and any necessary declarations. Complete the portal's contributions and interests fields. These personal and institutional facts have not been inferred.
3. Review and approve the manuscript, all citations, AI-use disclosure and code/data statements. Check previous dissemination, possible overlap, sponsor obligations and upload preview. AI drafting went beyond copy editing. No human sign-off is claimed.
4. Confirm APC arrangements and request any applicable relief at submission.

## Residual scientific risks

No direct federated training or deployment evaluation was performed. The HITL-IoT exercise replays selected reviewed cases using deliberation times as delay proxies. Supplied labels lack independent validation. Restoration makes containment at the empirical budget a feasibility check. Generalization to an entire network, malware-specific miss risk or prospective coverage remains unsupported. A compatible information cap can still be false. Population-specific validation, stable sampling and control across repeated targets matter, especially under model changes, correlated clients and changing verification policies. Prospective independent adjudication would address an empirical question reviewers may raise. The paper makes no robustness or federation-wide guarantee. These limits remain after editing.

## Final repository

One canonical manuscript in /home/naslouby/Projects/TrajCert/paper. Git shows 14 modified tracked files (latexmkrc, main.tex, main.pdf, main.bbl, references.bib and nine section files), four removed obsolete template files (LICENSE-imsart, imsart-number.bst, imsart.cls and imsart.sty), and new README, audit directory and three official template files. Nine additional local PDFs follow the existing ignore rule. No staged changes. Git diff whitespace checks passed.

    paper/
      .gitignore  README.md  latexmkrc
      main.tex  main.pdf  main.bbl  references.bib
      sections/  introduction, related_work, identification, limits,
                 inference, threshold, results, discussion, appendix (.tex)
      template/  svjour3.cls  svglov3.clo  spmpsci.bst
      figures/   certification_power.pdf  information_profile.pdf
      scripts/   figures.py  fixed_count_checks.py  information_rates.py
      references_pdf/  32 reading copies
      audits/    state, checkpoints, manifests, preservation checks and reports

Review progress.json before any recovery. No repeat migration or literature search is needed for this validated PDF.
