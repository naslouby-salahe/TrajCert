# TrajCert — Phase 5: Final Manuscript Audit, Scientific Strengthening and JRIE Submission Readiness

## 1. Mission and execution context

Act as a senior research scientist, mathematical statistician, cybersecurity researcher, adversarial peer reviewer, scientific editor, reproducibility auditor and Springer Nature submission specialist.

Your mission is to execute Phase 5 of the TrajCert research project and produce the strongest scientifically defensible, mathematically rigorous, professionally written and publication-ready version of the existing manuscript.

The project has already completed its research, implementation, experimental evaluation, manuscript development and previous revision phases.

This is a final quality-assurance and scientific-strengthening campaign. It is not a new research campaign.

The primary objectives are to:

- Verify the complete scientific, mathematical, methodological and numerical integrity of the manuscript.
- Detect regressions introduced during previous revisions and editorial processing.
- Resolve all legitimate outstanding findings from previous reviews and audits.
- Maximize the visibility and credibility of TrajCert's genuine scientific added value.
- Strengthen its positioning within IoT security, reliable intelligent environments and the author's doctoral research.
- Improve its acceptance prospects at the Journal of Reliable Intelligent Environments.
- Preserve existing satisfactory manuscript content wherever possible.
- Establish evidence-based submission readiness.

Prefer minimal, surgical corrections. However, more substantial manuscript-level revisions are authorized when necessary to resolve a meaningful scientific, mathematical, structural or publication-related weakness.

Do not sacrifice scientific quality merely to minimize the Git diff.

The entire execution must be persistent, idempotent, interruption-resistant and recoverable by another agent without access to the original conversation.

---

## 2. Project identification and authoritative paths

**Project:** TrajCert

**Current title:** TrajCert: Sequential Risk Certification for IoT Intrusion Detection under Informative Missingness

**Repository:**

```text
/home/naslouby/Projects/TrajCert
```

Windows equivalent:

```text
\\wsl.localhost\Ubuntu\home\naslouby\Projects\TrajCert
```

**Authoritative editable manuscript:**

```text
/home/naslouby/Projects/TrajCert/paper/main.tex
```

**Manuscript section files:**

```text
/home/naslouby/Projects/TrajCert/paper/sections
```

Inspect the actual LaTeX inclusion graph to identify every authoritative source, including any files located outside the sections directory.

**Authoritative compiled manuscript:**

```text
/home/naslouby/Projects/TrajCert/paper/main.pdf
```

**Initial-paper review:**

```text
C:\Users\naslo\Downloads\revue_manuscrit_TrajCert.pdf
```

WSL equivalent:

```text
/mnt/c/Users/naslo/Downloads/revue_manuscrit_TrajCert.pdf
```

**Existing project audits:**

```text
/home/naslouby/Projects/TrajCert/paper/audits
```

**JRIE finalization records:**

```text
/home/naslouby/Projects/TrajCert/paper/audits/jrie/finalization
```

**Public repository currently identified in the manuscript:**

```text
https://github.com/naslouby-salahe/TrajCert
```

**Target journal:**

Journal of Reliable Intelligent Environments (JRIE), Springer Nature.

The manuscript inspected during preparation of these instructions contained 26 pages, four main figures, two main tables, two appendix tables and 38 numbered references.

These counts describe the inspected version, not an immutable requirement. Establish the actual current baseline before proceeding.

Do not restore an older manuscript merely because its structure matches an earlier audit.

The current JRIE manuscript supersedes earlier candidate-journal manuscripts, including earlier EJS-oriented versions.

---

## 3. Absolute scope restrictions

This phase is strictly manuscript-only.

The following operations are prohibited:

- Running new experiments.
- Rerunning previous experiments.
- Rerunning simulation campaigns.
- Executing numerical solvers to regenerate experimental findings.
- Rebenchmarking execution times.
- Changing experimental or methodological source code.
- Modifying tests associated with the research implementation.
- Modifying datasets, dataset preprocessing or generating laws.
- Changing random seeds, parameters, configurations or evaluation protocols.
- Regenerating or replacing experimental outputs.
- Altering existing experimental figures or their underlying data.
- Fabricating experimental evidence.
- Introducing unimplemented methodology into the manuscript.
- Claiming prospective validation or federated experiments that did not occur.
- Artificially inflating novelty, generalizability or superiority.
- Inventing missing provenance or implementation guarantees.

The following operations are authorized:

- Reading existing code, tests, datasets, logs, manifests and experimental artifacts.
- Inspecting existing numerical outputs and archived execution evidence.
- Performing simple arithmetic verification using existing values.
- Independently examining mathematical reasoning and proofs.
- Correcting manuscript mathematical statements where rigorously justified.
- Improving LaTeX source files, bibliography entries and manuscript presentation.
- Creating conceptual diagrams or manuscript tables derived entirely from existing evidence.
- Downloading legitimate, relevant bibliographic references into the existing reference organization.
- Compiling the manuscript and inspecting its rendered pages.
- Creating persistent audit and execution records.

Do not disguise an experimental rerun as a verification task.

If a scientific issue genuinely requires additional implementation, experiments or empirical evidence, document it as outside the authorized scope. Correct or narrow the associated manuscript claim when scientifically appropriate.

---

## 4. Scientific identity and doctoral research alignment

The author's doctoral thesis is:

**Collaborative Malware Detection with Federated Learning in IoT Networks.**

TrajCert must remain clearly connected to this research direction.

Its appropriate scientific identity is:

**A timing-aware statistical assurance and sequential risk certification framework for deployed IoT intrusion and malware detection systems, including detectors trained collaboratively through federated learning.**

TrajCert addresses an important reliability problem arising after deployment.

Participating IoT sites may share a detector through collaborative training while retaining different:

- Local network traffic distributions.
- Verification procedures.
- Investigation delays.
- Analyst resources.
- Access to device logs.
- Referral policies.
- Unresolved-case proportions.
- Outcome-dependent verification mechanisms.

Consequently, sharing a detection model does not establish that its population risk is equally identifiable or certifiable at all participating sites.

TrajCert complements collaborative malware detection by addressing this assurance gap.

Maintain the following distinction:

| Collaborative malware detection | TrajCert |
|---|---|
| Develops or trains detection models | Audits deployed detection models |
| Aggregates learning information | Evaluates local verification evidence |
| Produces predictions | Produces conditional statistical risk certificates |
| Targets detection performance | Targets reliability and population-risk assurance |
| May use federated learning | Can complement federated deployments |
| Requires evaluation of predictive outcomes | Addresses incomplete and informative verification |

Strengthen the doctoral connection naturally throughout the introduction, related work, practical interpretation, cross-population evaluation, discussion and conclusion.

Do not artificially add federated learning terminology to every section.

Do not claim that TrajCert:

- Implements a federated learning algorithm.
- Changes model aggregation.
- Improves malware detection accuracy.
- Provides federated optimization guarantees.
- Establishes communication efficiency.
- Was evaluated in a live federated environment.
- Automatically provides federation-wide certification.
- Provides privacy or poisoning robustness guarantees.

A local certificate applies to its specified population and assumptions. Simultaneous or federation-wide certification requires appropriate population definitions, error allocation and additional justification.

The paper's connection to federated learning must be scientifically meaningful rather than cosmetic.

---

# Phase 5 execution workflow

## 5.1 — Initialization, baseline preservation and historical reconciliation

Before editing anything:

1. Inspect the repository structure, Git status, branches, recent commits and relevant manuscript history.
2. Identify all modified and untracked files.
3. Preserve unrelated user changes.
4. Identify the authoritative JRIE manuscript and its complete source dependencies.
5. Inspect all relevant existing audits under `paper/audits`.
6. Examine the JRIE finalization records in detail.
7. Read the initial-paper review located in the Windows Downloads directory.
8. Locate previous manuscript versions and correction manifests.
9. Locate existing experimental evidence, logs, numerical ledgers and provenance records.
10. Establish the current manuscript compilation status.

Create a protected, recoverable baseline of the actual current manuscript, including existing uncommitted manuscript changes.

Record:

- Current Git branch and HEAD.
- Existing working-tree modifications.
- Manuscript source checksums.
- Compiled PDF checksum.
- Page count.
- Word count.
- Abstract word count.
- Keywords.
- Section structure.
- Theorem, proposition and corollary inventory.
- Equation inventory.
- Figure and table inventory.
- Reference count.
- Declaration inventory.
- Compilation warnings.
- Protected experimental file checksums.

Identify the historical changes between earlier manuscript versions and the current JRIE version.

Pay particular attention to previous corrections involving:

- The transition from a primarily mathematical manuscript to an IoT security assurance manuscript.
- The introduction of HITL-IoT evidence.
- The expanded sequential certification theory.
- Conservative numerical verification.
- Direct certification checks.
- Cross-population borrowing.
- The JRIE template migration.
- Administrative declarations.
- Numerical claims previously removed because supporting evidence was insufficient.

Never reintroduce obsolete claims or restore old wording simply because it appears in an earlier manuscript.

### Historical numerical evidence gaps

Previous finalization records reportedly identified seven specific numerical evidence gaps.

The reported manuscript-level resolution was:

| Identifier | Previously reported resolution |
|---|---|
| N0516 | Unsupported claim removed |
| N0517 | Unsupported claim removed |
| N0537 | Unsupported claim removed |
| N0538 | Unsupported attribution removed |
| N0539 | Unsupported attribution removed |
| N0536 | Claim preserved |
| N0540 | Claim preserved |

The aggregate results from the 24-setting computational comparison were reportedly retained.

Locate the original numerical ledger and verify these exact identifiers, their meanings, their evidence and their current resolution status.

Do not invent their original numerical contents if they cannot be recovered.

Do not assume that removal of an unsupported attribution constitutes independent verification of the underlying result.

Confirm that the earlier unsupported claims have not reappeared during subsequent revisions.

### Persistent execution directory

Use:

```text
paper/audits/jrie/phase5/
```

Reuse existing verified audit records rather than duplicating them unnecessarily.

Suggested organization:

```text
phase5/
├── README.md
├── execution_manifest.json
├── progress.md
├── baseline/
│   ├── baseline_manifest.json
│   ├── manuscript_snapshot/
│   └── protected_files.sha256
├── audits/
│   ├── scientific_integrity.md
│   ├── mathematical_integrity.md
│   ├── numerical_traceability.csv
│   ├── previous_review_matrix.csv
│   ├── adversarial_review_01.md
│   ├── contribution_positioning.md
│   ├── phd_alignment.md
│   ├── jrie_compliance.md
│   ├── bibliography_audit.csv
│   ├── adversarial_review_02.md
│   └── regression_audit.md
├── corrections/
│   ├── correction_manifest.json
│   └── change_log.md
├── verification/
│   ├── compilation.md
│   ├── visual_audit.md
│   └── protected_files_verification.md
└── final/
    ├── submission_readiness.md
    └── outstanding_author_actions.md
```

Adapt this structure when equivalent records already exist.

Do not create redundant manuscript directories, alternative authoritative papers or unnecessary copies of large experimental artifacts.

---

## 5.2 — Comprehensive scientific and mathematical integrity audit

Audit every section, equation, theorem, proof, figure, table, caption, appendix and declaration.

Do not limit the audit to the abstract, introduction, discussion and conclusion.

### 5.2.1 — Verify the complete scientific model

TrajCert's current framework includes the following quantities:

| Symbol | Meaning |
|---|---|
| Y | Binary harmful outcome or specified detection error |
| θ | Population risk |
| T | Verification or resolution time |
| H | Fixed verification deadline |
| Z | Observed resolution band or unresolved state |
| R | Resolution indicator |
| K | Number of resolved time bands |
| aₖ | Resolved harmful probability in band k |
| bₖ | Resolved non-harmful probability in band k |
| a, b | Aggregate resolved harmful and non-harmful masses |
| c | Unresolved probability mass |
| r | Resolved probability mass |
| u | Unknown unresolved harmful probability mass |
| q | Resolved harm rate |
| ρ | Externally justified mutual-information cap |
| τ | Observable compatibility floor |
| Δ | Observable information gain from refinement |
| β | Maximum acceptable population risk |
| δ | Statistical error tolerance |
| U | Sharp population upper-risk endpoint |
| V̄ₙ | Conservative sequential upper-risk enclosure |

Verify the precise definitions against the current source.

Audit the consistency of:

- The binary outcome and eligible population.
- The fixed verification horizon.
- Entry ordering and maturation.
- Observation categories and their probabilities.
- The unidentified unresolved harmful mass.
- The mutual-information restriction.
- Natural logarithms and information units.
- Nested partition refinement.
- The sharp identified interval.
- Compatibility and incompatibility.
- Population-level safety frontiers.
- Sequential certification.
- Time-uniform error control.
- Power-one certification.
- Optimal first-order sampling requirements.
- Conservative numerical projection.

In particular, verify the relationships:

- θ = a + u.
- r = a + b = 1 − c.
- 0 ≤ u ≤ c.
- I(Y; Z) ≤ ρ.
- Sₚ(u) = τ + J(u).
- S_F(u) − S_C(u) = Δ.
- The identified set is empty when the cap contradicts the compatibility floor.

Verify entropy conventions, zero-probability cases, degenerate distributions and boundary conditions.

Do not assume that a mathematical expression is correct merely because it appeared in a previous verified version.

### 5.2.2 — Audit all theoretical contributions

Independently examine:

- Theorem 3.1: Sharp interval.
- Proposition 4.1: Translation and strict gain.
- Theorem 4.2: Safety frontier.
- Remark 4.3: Alternative odds restrictions.
- Theorem 5.1: Certification boundary.
- Corollary 5.2: When timing makes power one possible.
- Theorem 5.3: Sampling cost and equality under refinement.
- Theorem 6.1: Time-uniform projection.
- Proposition 6.2: Two linear-time checks.
- Proposition 6.3: Eventual certification on coverage.
- Proposition 6.4: Search invariant.
- All supporting proofs and appendix derivations.

Adapt the inventory to the actual current numbering.

Verify:

- All assumptions used in each proof are present in its statement.
- All mathematical claims are valid over their stated domains.
- Strict and non-strict inequalities are correctly distinguished.
- Null and alternative hypotheses are correct.
- Quantifiers are consistent.
- Equality cases are justified.
- Limiting arguments are valid.
- Claims concerning optimality are precisely scoped.
- Degenerate cases do not silently violate the stated assumptions.
- The practical procedure is not attributed guarantees belonging only to a theoretical benchmark.

Do not rewrite valid proofs merely to change their style.

### 5.2.3 — Mandatory correction: positive resolution probability

The inspected introduction contains the following scientifically incorrect implication:

> If all cases have some non-zero probability of being closed by the reporting deadline, regardless of the true state, then the closed cases will reveal the true rate of error.

Positive verification probabilities do not establish representativeness.

For example:

- Population error rate: 10%.
- Resolution probability for erroneous decisions: 20%.
- Resolution probability for correct decisions: 80%.

The resulting error rate among resolved decisions is approximately 2.70%, despite both resolution probabilities being positive.

Correct the relevant sentence to require independence between harm and resolution status, or the equivalent equality of resolved and unresolved harm rates when these groups have positive mass.

Distinguish:

- Positivity.
- Ignorable verification.
- Informative missingness.
- Equality of resolved and population risk.

This is a critical correction because informative missingness is fundamental to TrajCert's motivation.

Do not add the counterexample to the paper unless it improves the exposition without unnecessary duplication.

### 5.2.4 — Mandatory correction: Theorem 5.3 support assumptions

The inspected theorem refers to the refined law assigning positive mass to all bands, while its proof invokes full support of the refined observable categorical law.

These are not necessarily equivalent.

A band may have positive aggregate probability while one of its harmful or non-harmful cells has zero probability.

Determine the exact condition required by the proof.

Either:

- Align the theorem statement with the justified full-support assumption; or
- Establish a rigorously justified equality condition covering the relevant zero-probability categories.

Prefer the smallest correction that guarantees mathematical validity.

Do not weaken assumptions without proof.

### 5.2.5 — Mandatory correction: Theorem 5.3 optimality statement

The inspected theorem refers ambiguously to the left- and right-hand sides of Equation (4) having limiting ratio one.

Equation (4) defines the theoretical stopping condition, not the displayed expected-sampling-cost inequality.

Correct the statement so that it explicitly identifies the theoretical stopping rule and its expected stopping time.

The intended result, subject to verification against the proof, is:

\[
\lim_{\delta\downarrow0}
\frac{\mathbb E_p[T^*_\delta]}{\log(1/\delta)}
=
\frac{1}{\mathcal I(p)}.
\]

The population law and partition remain fixed.

Ensure that:

- The lower bound applies to the appropriate valid power-one rules.
- The asymptotic equality applies to the theoretical stopping rule established in Section 5.
- The result is not presented as optimality of the implemented coordinatewise procedure.
- The estimated numerical KL rates are not treated as rigorously certified optimization results.

Also inspect surrounding phrases such as “As defined in (4)” for ambiguous references to the information rate or stopping rule.

### 5.2.6 — Population certification versus sequential certification

This distinction is central to the manuscript.

At the population level, compatible risk at or below β can satisfy the safety condition.

For power-one sequential certification, the relevant sharp upper-risk endpoint must lie strictly below β.

Verify the exact role of:

\[
U\leq\beta
\]

versus:

\[
U<\beta.
\]

The main refinement condition is:

\[
\boxed{U_F<\beta\leq U_C}
\]

Preserve this condition exactly.

Audit the information-budget interval in Corollary 5.2, including all open and closed endpoints, compatibility restrictions and threshold boundary cases.

Do not imply that an endpoint rule has zero certification probability whenever power one is impossible.

Under the theorem's conditions, its eventual certification probability is at most δ.

### 5.2.7 — Clarify FNR and FPR applicability

The current observation model assumes a specified eligible population with a potentially hidden binary outcome.

False-negative and false-positive rates may require denominator membership that is itself unknown.

Clarify the distinction between:

- Overall disagreement over a known eligible population.
- Class-conditional error when class membership is independently established.
- Situations where both outcome and denominator membership remain unresolved.

The final case is not automatically covered by the current model.

Do not imply that FNR or FPR can always be certified from unresolved intrusion detection decisions without additional assumptions.

Ensure that alert-only auditing is not presented as sufficient to assess missed attacks.

### 5.2.8 — Verify the inference and numerical safeguards

Independently assess:

- Jeffreys beta-binomial mixture construction.
- Coordinatewise confidence sequences.
- Running intersections.
- Simplex intersection.
- Allocation of δ across categories.
- The conditional-law assumption.
- Boundary cases of likelihood ratios.
- Projection over all admissible completions.
- Simultaneous sensitivity analysis across valid budgets and thresholds.
- Selection across multiple partitions.
- Support checks.
- G₀ and G₁ threshold checks.
- Guard conditions.
- Conservative branch-and-bound.
- Early termination.
- Verified feasible witnesses.
- Upper-enclosure preservation.
- Empty confidence regions.
- Compatibility diagnostics.
- Minimum-count gates.
- Failure-safe behavior when a numerical sign cannot be established.

Do not describe separate coordinatewise likelihood constructions as requiring independence between multinomial coordinates.

Do not confuse reuse of a confidence region across sensitivity budgets with permission to choose an unjustified cap after seeing the data.

Verify the distinction between Proposition 6.3's eventual certification on the coverage event and Theorem 5.1's theoretical power-one benchmark.

Ensure that the five monitoring states remain scientifically and computationally accurate:

1. Insufficient evidence.
2. Model incompatible.
3. Intrinsically uncertifiable.
4. Certified.
5. Uncertified.

Failure to prove incompatibility is not proof of compatibility.

Failure to certify is not proof that the detector is unsafe.

---

## 5.3 — Initial-paper reviewer and supervisor remarks

Read the complete initial-paper review from:

```text
/mnt/c/Users/naslo/Downloads/revue_manuscrit_TrajCert.pdf
```

The review was written against an earlier version with a substantially different structure, numbering and evidence base.

Do not mechanically restore its suggested paragraphs or historical section numbering.

The current manuscript already appears to address many of its recommendations.

Construct an individual traceability matrix covering every numbered remark, supplementary recommendation, scientific concern and submission priority.

Use the statuses:

- Fully resolved.
- Partially resolved.
- Unresolved.
- Superseded by a stronger correction.
- No longer applicable.
- Blocked by the manuscript-only scope.
- Awaiting author confirmation.

For each remark, record the original concern, source page, current manuscript location, evidence, status and necessary action.

### 5.3.1 — Introduction and structural recommendations

The initial review requested:

- An applied motivation before mathematical formalization.
- A clear explanation of informative verification and MNAR.
- Explicit integration of partial identification, informative timing and anytime-valid inference.
- Explicit research questions.
- Explicit contributions.
- A manuscript organization paragraph.
- Introductory transitions for major sections.
- Proper numbered related-work subsections.

The current version already contains an IoT-specific two-site scenario, MNAR discussion, three research questions, four contributions, a manuscript roadmap and numbered related-work subsections.

Verify their adequacy rather than duplicating them.

Retain the stronger IoT-specific orientation instead of restoring broad clinical or industrial motivation from the earlier draft.

### 5.3.2 — Twenty major scientific remarks

The original review identified the following twenty concerns. Assess each individually.

| ID | Original concern |
|---|---|
| R01 | Reduce abstract density and clarify identification, refinement and sequential certification |
| R02 | Provide a concrete example of delayed or unavailable adverse-outcome verification |
| R03 | Distinguish ρ, β and δ early in the manuscript |
| R04 | Separate partial identification, sensitivity analysis and sequential inference |
| R05 | Explain aₖ, bₖ, c and u through a simple numerical example |
| R06 | Explain the interval property and sharpness of the identification theorem |
| R07 | Explain why Δ is observable and independent of the unresolved harmful mass |
| R08 | Introduce and interpret the information-profile and certification-frontier figure |
| R09 | Clarify stable categorical sampling and predefined maturation |
| R10 | Distinguish theoretical numerical conservatism from implementation-level verification |
| R11 | Provide a flowchart showing the five diagnostic states |
| R12 | Justify synthetic generating laws and simulation parameters |
| R13 | Improve experimental provenance and address unavailable historical commit information |
| R14 | Avoid generalizing the 5,000-versus-50,000 observation comparison |
| R15 | Explain why uninformative finer partitions may reduce finite-sample power |
| R16 | Separate empirical coverage diagnostics from theoretical guarantees |
| R17 | Document exact hardware and software used for runtime benchmarks |
| R18 | Explain consequences of violating stationarity |
| R19 | Provide a realistic application or domain-specific evaluation |
| R20 | State the conditional guarantees and empirical limitations in the conclusion |

Preliminary reconciliation indicates that R02, R05–R07, R09, R11, R15, R17–R19 have substantial corresponding material in the current manuscript.

The current HITL-IoT replay changes the earlier exclusively synthetic evaluation concern, but does not eliminate the absence of prospective validation.

R03, R10, R12–R14, R16 and R20 require especially careful verification.

Do not declare any remark resolved solely on the basis of this preliminary assessment.

### 5.3.3 — Three priority scientific difficulties

The initial review identified three central concerns.

**A. Numerical validity**

Distinguish:

- Mathematical validity of the ideal inference method.
- Validity conditional on conservative numerical execution.
- Evidence from numerical verification and stress tests.

The current manuscript introduces Arb midpoint-radius arithmetic, independent optimization checks, outward rounding and conservative termination behavior.

Verify these improvements against existing implementation and audit evidence.

Do not claim exhaustive formal verification of the complete implementation.

**B. Exclusively synthetic evaluation**

The earlier review requested an applied study involving incomplete binary outcomes and realistic verification delays.

The current manuscript includes the retrospective HITL-IoT analysis of 10,227 reviewed records.

Recognize that this addresses the absence of any empirical application.

Nevertheless, retain the limitations concerning retrospective replay, delay proxies, supplied reference labels and selected-cohort representativeness.

Do not request another empirical study during Phase 5.

**C. Choice of ρ**

The review requested a defensible method for interpreting and selecting the information cap.

The current Section 8.2 already discusses historical audits, sensitivity ranges, transferability, the compatibility floor and the safety frontier.

Verify that these recommendations are sufficiently operational and that the manuscript never suggests choosing ρ solely to achieve certification.

### 5.3.4 — Requested references

The initial review recommended the following foundations:

- Scharfstein, Rotnitzky and Robins (1999), *Adjusting for Nonignorable Drop-Out Using Semiparametric Nonresponse Models*.
- Tsiatis (2006), *Semiparametric Theory and Missing Data*.
- Rotnitzky et al. (2001), *Methods for Conducting Sensitivity Analysis of Trials with Potentially Nonignorable Competing Causes of Censoring*.
- Grünwald, de Heide and Koolen (2024), *Safe Testing*.

These appear to have been incorporated into the current bibliography.

Verify their metadata, local availability, citation placement and relevance.

Do not duplicate them under different citation keys.

### 5.3.5 — Figures, tables and conceptual diagram

The earlier review requested:

- A conceptual overview of the complete TrajCert methodology.
- A decision-state flowchart.
- Proper introductory references to each figure and table.
- Separate interpretation of information profiles, simulation scenarios and computational results.
- A clear explanation of empirical coverage diagnostics.
- A stronger conclusion.

The current Figure 1 provides a conceptual framework, Figure 2 provides the decision gates, Figure 3 presents information profiles and Figure 4 presents sequential simulation results.

Reconcile the original figure and table recommendations with their current equivalents.

Do not add duplicate conceptual diagrams merely because the original review requested them.

---

## 5.4 — Recent manuscript audits: mandatory findings to reconcile

Two additional critical audits examined a recent 26-page version of TrajCert.

Their relevant contents are embedded below because the executing agent may not have access to those original audit documents.

Treat the findings as leads requiring verification, not as unquestionable instructions.

### 5.4.1 — Critical and high-priority findings

| ID | Finding | Required action |
|---|---|---|
| A01 | Incorrect positive-resolution-probability implication | Correct if present |
| A02 | Theorem 5.3 support mismatch | Resolve mathematically |
| A03 | Theorem 5.3 ambiguous asymptotic statement | Correct explicitly |
| A04 | FNR/FPR denominator ambiguity | Clarify model applicability |
| A05 | Theoretical and implemented rules insufficiently distinguished | Strengthen separation |
| A06 | Operational glossary appears too late | Move or integrate into Section 3 |
| A07 | Main table citation order is inverted | Correct numbering and placement |
| A08 | Reported Figure 1 clipping | Inspect current rendering; fix only if present |
| A09 | Inline arXiv references lack conventional entries | Resolve according to publication status and JRIE policy |
| A10 | Section 6.3 begins with an abrupt transition | Add a concise methodological bridge |
| A11 | Possible `Traj Cert` spacing typo | Search and correct if present |
| A12 | Possible Reference [37] page-number error | Preserve verified official metadata |
| A13 | Possible Reference [14] DOI formatting issue | Verify underlying DOI and rendered formatting |
| A14 | Wilson comparator interpretation unclear | Clarify guarantees and observed outcomes |
| A15 | Enrollment representativeness insufficiently explicit | Strengthen population definition |

Important historical reconciliation:

- The reported Figure 1 clipping was not apparent in the latest rendered PDF inspected during preparation of this prompt. Do not change a correctly rendered diagram unnecessarily.
- The reported `Traj Cert` typo may already have been corrected.
- Zhang et al.'s PMLR article officially lists pages 154241–154262. Do not shorten or modify this range simply because it looks unusual.
- A DOI split visually across lines is not necessarily malformed in the bibliography source.
- JRIE distinguishes published or accepted references from unpublished works. Verify the status of every preprint before changing citation treatment.

### 5.4.2 — Operational notation table

The current manuscript refers to Table 2 in Section 3, although the table itself appears much later in Section 8.1.

Table 1 currently presents HITL-IoT results.

This creates both a readability problem and a potential journal-compliance problem.

Prefer moving the operational notation table into Section 3 and letting LaTeX number it naturally as Table 1.

The HITL-IoT table should then become Table 2.

Update every reference consistently, including Section 8.1.

Consider extending the early glossary to include important quantities such as a, b, c, u, q, D and Δ, where doing so genuinely improves readability.

Avoid turning the glossary into an excessively large notation table.

### 5.4.3 — Section 6.3 transition

The current opening begins approximately:

> So it is only necessary to search over triples (a, b, u)...

Introduce the purpose of the search before describing its reduced parameterization.

Explain how conservative projection complements the support and direct threshold checks when:

- A direct check is inconclusive.
- A full upper-risk enclosure is required.
- A sensitivity curve is required.

Clearly distinguish the recommended operational workflow from what was actually executed in each experiment.

### 5.4.4 — Optional structural improvements

Evaluate the following proposals.

**Related-work comparison table**

A concise conceptual comparison may distinguish:

- IDS uncertainty estimation.
- Selective-labeling methods.
- Delayed-label malware evaluation.
- Callback and shadow-variable approaches.
- MNAR sensitivity analysis.
- Information-constrained partial identification.
- Confidence sequences.
- Power-one sequential testing.
- TrajCert.

Prefer an evidence-supported conceptual comparison over a simplistic checkmark matrix.

Do not claim that all related methods lack capabilities without verifying the original publications.

**Algorithmic summary**

Consider adding one concise algorithm or procedure description covering:

- Input and population definitions.
- Maturation of cases.
- Confidence-region update.
- Compatibility diagnostics.
- Support and direct threshold checks.
- Conservative search when required.
- Final diagnostic state.

The algorithm must faithfully represent either the implemented procedure or an explicitly identified recommended operational arrangement.

Do not present recommended but unexecuted combinations as evaluated methodology.

Avoid duplicating Figure 2 if a short algorithm provides no additional value.

**Running example**

The manuscript already uses a two-band numerical example across several sections.

Improve its continuity with concise references where helpful.

Do not create unnecessary boxes or repeat the same numbers throughout the manuscript.

**Operational implications**

Where a theorem's significance is difficult for an applied reader to identify, add a concise explanatory sentence.

Prioritize Theorems 3.1, 4.2, 5.1, 5.3 and 6.1.

Do not add repetitive statements after every proof.

---

## 5.5 — Scientific contribution and added-value optimization

This is one of the most important execution stages.

TrajCert's principal contribution is not simply that more detailed timing records produce tighter bounds.

Its stronger scientific contribution is:

**Under informative missingness and a common valid information cap, the design of verification records can determine whether population-level security assurance is fundamentally attainable, even with unlimited observations.**

Build the manuscript's scientific identity around this result.

### 5.5.1 — Five genuine contribution dimensions

Ensure that the contribution presentation clearly communicates the following dimensions, whether grouped into four or five manuscript contributions.

| Contribution | Scientific value |
|---|---|
| Sharp information-constrained identification | Exact characterization of compatible population risks through a one-dimensional information profile |
| Exact timing refinement | Observable translation of that profile and precise conditions for strict improvement |
| Fundamental certification boundary | Characterization of when certification is statistically unattainable or can achieve power one |
| Optimal sampling requirements | First-order expected sampling cost and conditions determining the value of finer records |
| Operational conservative certification | Time-uniform inference, linear-time checks and conservative numerical enclosures |

The empirical evaluation supports and illustrates these contributions.

Do not inflate the number of contributions by counting every theorem, proposition or implementation detail as an independent innovation.

### 5.5.2 — Foreground the strongest theorem

The distinction

\[
U_F<\beta\leq U_C
\]

should be one of the paper's most visible results.

Under the stated assumptions, this condition identifies when finer verification records convert a problem with power at most δ into one permitting power-one certification.

Emphasize that the gain arises without:

- Retraining the intrusion detector.
- Changing its predictions.
- Extending the verification deadline.
- Acquiring additional resolved labels at that deadline.
- Changing the underlying population risk.

Only the information retained in the verification records changes.

Do not imply that this advantage exists for every population, cap, threshold or partition.

### 5.5.3 — Strengthen the abstract

Retain the strongest verified numerical results and the scientific scope of the existing abstract.

Improve its structure around:

1. Post-deployment intrusion detection reliability under informative verification.
2. The limitation of simply collecting more incomplete observations.
3. Timing-aware information-constrained risk certification.
4. The exact certification-feasibility boundary.
5. Time-uniform inference and optimal sampling-cost characterization.
6. Practical conservative threshold checks.
7. The strongest existing simulation evidence.
8. The retrospective HITL-IoT application.

The abstract should make the contribution immediately understandable to an intelligent-environments or cybersecurity reviewer.

Do not overload it with every numerical result.

Keep it within JRIE's 150–250-word requirement.

### 5.5.4 — Strengthen the introduction

The introduction should establish an operational problem before mathematical detail:

A deployed detector produces alerts and non-alert decisions. A representative population is enrolled into an audit. Some outcomes are verified before a fixed deadline, while others remain unresolved. If timely verification depends on the outcome, resolved cases may give a misleading impression of detector reliability.

TrajCert determines which population risks remain compatible with the available evidence and assumptions, and whether the desired risk limit can be certified.

Clearly distinguish:

| Research direction | Primary question |
|---|---|
| Malware and intrusion detection | Can malicious activity be detected? |
| Prediction uncertainty | How reliable is an individual prediction? |
| Missing-data inference | What risks remain compatible with incomplete observations? |
| TrajCert | Can population-level risk be certified, and can verification timing change that answer? |

Preserve the existing two-site motivation if it remains scientifically sound.

Evaluate adding or integrating a research question concerning optimal expected sampling cost and the equality conditions under refinement.

The current three research questions already address identification, timing and sequential inference. Ensure that the optimal-information-rate contribution is also explicitly represented, without unnecessarily increasing the number of research questions.

### 5.5.5 — Novelty differentiation

TrajCert should be positioned in relation to, not in isolation from, existing scientific foundations.

In particular, preserve the acknowledgment of Jiang, Wei and Kocaoglu's information-constrained partial-identification work.

Verify the stated relationship to the binary specialization of their Theorem 3.2.

Also examine the relationship to:

- Lindon and Malek's anytime-valid multinomial inference.
- Safe testing.
- Confidence-sequence methodology.
- Selective-labeling approaches.
- Nonignorable missingness and sensitivity analysis.
- Recent power-one sequential testing results.
- Prediction-powered risk monitoring.
- Delayed-label malware evaluation.

The originality should be presented as the verified combination and characterization of:

Endpoint identification → timing refinement → exact safety frontier → sequential certification boundary → optimal information rate → conservative operational procedure.

Do not claim that TrajCert invented mutual information, partial identification, confidence sequences, KL projections or sequential testing.

Do not introduce an unsupported “first-ever” claim.

### 5.5.6 — Title and keywords

The current title is accurate and should remain the default.

An optional alternative is:

**TrajCert: Timing-Aware Sequential Risk Certification for IoT Intrusion Detection under Informative Missingness**

Evaluate whether the additional wording improves indexing and communicates the distinctive mechanism.

Do not change the title unnecessarily.

Do not insert federated learning into the title unless the actual scientific contribution supports it.

Review keywords within the journal's four-to-six keyword requirement.

Potential concepts include:

- IoT intrusion detection.
- Reliability assurance.
- Risk certification.
- Informative missingness.
- Partial identification.
- Sequential inference.
- Anytime-valid inference.
- Delayed verification.

Select the most accurate and discoverable combination without exceeding the limit.

---

## 5.6 — Experimental and numerical traceability

Establish a claim-to-evidence ledger for all important numerical statements.

Every substantive reported result must be connected to existing evidence, not merely to another manuscript paragraph.

The ledger should identify:

- Stable numerical claim ID.
- Current manuscript location.
- Exact value and units.
- Experimental condition.
- Source artifact path.
- Relevant row, key or record identifier.
- Existing provenance.
- Verification method.
- Verification status.
- Required correction.

Use existing raw outputs, result summaries, configurations, logs and analysis artifacts.

Do not rerun experiments or regenerate results.

The following numerical anchors are extracted from the inspected manuscript and recent audits. They must be independently reconciled against existing repository evidence.

### 5.6.1 — Evaluation inventory

| Item | Reported count |
|---|---:|
| Synthetic generating laws | 14 |
| Population decision comparisons | 1,620 |
| Sequential simulation conditions | 32 |
| Main condition-level stream evaluations | 3,200 |
| Short-stream stress-test evaluations | 3,500 |
| Reviewed HITL-IoT records | 10,227 |
| Independent population solver comparison cases | 280 |
| Deterministic computational comparison settings | 24 |

Do not describe 3,200 or 6,700 as counts of mutually independent simulation histories.

Some histories were reused across partitions, budgets or conditions.

Distinguish independent replicates within conditions from overlapping condition-level evaluations.

### 5.6.2 — Main population-level timing contrast

For the strong-contrast generating law, verify:

- θ = 0.02.
- π₁ = 0.30.
- π₀ = 0.20.
- λ₁ = 1.50.
- λ₀ = −0.60.
- Common cap ρ = 0.08 nats.

Reported upper risks:

| Partition | Sharp upper risk |
|---|---:|
| K = 1 | 0.07962 |
| K = 2 | 0.05913 |
| K = 4 | 0.04976 |
| K = 8 | 0.04720 |

The change from K = 1 to K = 2 corresponds to:

- Approximately 2.049 percentage points of absolute upper-bound reduction.
- Approximately 25.73% relative upper-bound reduction.

These are reductions in the sharp upper risk bound.

They are not reductions in the detector's actual error rate.

Do not confuse this experiment with the separate late-harm population or the two-band running example.

### 5.6.3 — Fundamental sequential feasibility experiment

For the strong-contrast population at β = 0.07, ρ = 0.08 and δ = 0.05, verify the reported cumulative certifications by 50,000 matured observations.

| Partition | Certified streams |
|---|---:|
| K = 1 | 0/100 |
| K = 2 | 100/100 |
| K = 4 | 100/100 |
| K = 8 | 99/100 |

This experiment illustrates the certification boundary.

It should be emphasized in the abstract, results interpretation and conclusion.

Correct interpretation:

- Endpoint-only records cannot support power-one certification under the stated model.
- A valid endpoint-only procedure has eventual certification probability at most δ.
- Finer timing makes power-one certification theoretically attainable.
- The observed 0/100 and 100/100 frequencies describe the existing finite simulation conditions.

Do not interpret 100/100 as empirical proof that every future stream will certify.

### 5.6.4 — Matched control and identification–estimation trade-off

At β = 0.09, verify the following reported final frequencies.

| Partition | Informative timing | Matched control |
|---|---:|---:|
| K = 1 | 96/100 | 94/100 |
| K = 2 | 100/100 | 28/100 |
| K = 4 | 100/100 | 0/100 |
| K = 8 | 99/100 | 0/100 |

Verify that both laws share the relevant endpoint probabilities.

The matched control removes the timing contrast while maintaining the endpoint distribution.

Its importance is that it isolates the information benefit of timing from the mere addition of more categories.

Explain that:

- Population identification improves only under the relevant refinement conditions.
- More categories may increase finite-sample estimation uncertainty.
- Finer partitions do not universally improve certification frequency.
- Optimal information rates and realized finite-sample procedure performance are different quantities.

The matched control is a positive methodological contribution to the evaluation design, not an embarrassing result to hide.

### 5.6.5 — Earlier certification at β = 0.09

The inspected manuscript reports that, in the strong-contrast scenario:

- Two bands certified all 100 streams by 5,000 observations.
- Endpoint-only monitoring had certified none at that point.
- Endpoint-only monitoring certified 96 streams by 50,000 observations.
- Eight bands had not yet certified a stream at 5,000 observations.

Verify the exact conditions and look schedule.

Do not claim a universal tenfold sample-size reduction.

Do not compare censored certification times as though all streams were observed until their eventual stopping times.

### 5.6.6 — Population decision grid

Reported grid results:

| Comparison subset | Decision changes |
|---|---:|
| Complete design | 34/1,620 |
| Cap satisfied at tested resolution | 26/1,218 |
| Cap satisfied at finest resolution | 23/1,206 |

Verify every denominator and filtering condition.

Preserve the example where an invalid cap can lead to an apparently favorable population decision despite true risk exceeding the threshold.

Explain that:

- TrajCert establishes exact conditions for timing benefits.
- It does not claim those conditions are universally satisfied.
- The chosen grid is not an estimate of real-world improvement prevalence.
- The modest aggregate frequency does not diminish the theoretical characterization.

Do not hide unfavorable, invalid-cap or no-gain cases.

### 5.6.7 — Optimal information-rate estimates

At ρ = 0.08, β = 0.09 and δ = 0.05, the manuscript reports:

| K | Estimated information rate, nats/case | Approximate sampling-cost lower-bound estimate |
|---|---:|---:|
| 1 | 0.00083 | 3,600 |
| 2 | 0.01035 | 290 |
| 4 | 0.01434 | 210 |
| 8 | 0.01536 | 195 |

The corresponding approximate information-rate ratios are:

- 12.5 times for K = 2 compared with K = 1.
- 18.5 times for K = 8 compared with K = 1.

At β = 0.07, the endpoint information rate is reportedly zero, with approximate finite sampling-cost lower-bound estimates of 1,140, 530 and 460 for K = 2, 4 and 8.

Verify these values against existing results.

Explicitly state that:

- The information rates are numerical estimates.
- The quotients estimate theoretical expected-sampling lower bounds.
- They are not observed stopping times.
- They are not measured computational speedups.
- The numerical search does not establish exact feasibility or global optimality.

Preserve the appendix justification for excluding risks outside the searched interval, but do not confuse this with verification of the numerical optimum within that interval.

### 5.6.8 — Conventional comparator results

The inspected manuscript reports:

- A resolved-label Bernoulli confidence sequence falsely certified β = 0.04 in 7/100 streams under a late-harm scenario.
- A Wilson-based fixed-time comparison certified 71/100 low-prevalence streams by 500 observations, compared with 15/100 for the time-uniform endpoint procedure.

Verify the precise scenarios and comparator definitions.

For the Bernoulli result:

- Explain the failure caused by treating resolved labels as representative.
- Describe 7/100 as an observed false-certification frequency.
- Do not claim that seven events alone constitute statistically conclusive proof that the true false-certification probability exceeds 5%.
- Do not imply that confidence sequences themselves are invalid.

For the Wilson comparator:

- Clarify its fixed-time rather than time-uniform construction.
- Distinguish lack of repeated-look error adjustment from an observed false certificate.
- Do not label its 71 certifications false if the true risk is below β.

Present comparators accurately and avoid unfairly framing them as weak implementations.

### 5.6.9 — Deterministic computational comparison

The existing comparison includes 24 fixed-count settings involving:

- Two generating laws.
- Three observation totals.
- Four partitions.

Reported outcomes:

| Method | Certified settings |
|---|---:|
| Direct G₁ check | 11/24 |
| Capped search | 8/24 |
| Combined decisions | 12/24 |
| Both methods | 7/24 |
| Direct only | 4/24 |
| Search only | 1/24 |
| Neither | 12/24 |

Verify that the search uses the reported 20,000-node budget.

The current experiment compares G₁, not both direct checks.

Do not imply that G₀ and G₁ were both experimentally evaluated in all 24 settings.

Do not claim universal computational superiority.

The result demonstrates complementary decision behavior under the particular finite search budget and deterministic inputs.

Clearly distinguish the practical recommendation to use inexpensive checks first from the actual procedure executed in the sequential experiments.

### 5.6.10 — HITL-IoT empirical application

Verify the reported dataset and reviewed-cohort facts:

- Total deposited records: 127,845.
- Reviewed records: 10,227.
- Classifier disagreements within the reviewed cohort: 279.
- Reviewed attack records: 1,645.
- Other attack records: 17,532.
- Disagreements among other attack records: 1,073.
- Attack records in the deposited data: 19,177.
- Attack count reported in the accompanying description: 19,215.
- Human decisions differing from supplied reference labels in the reviewed cohort: 1,001.

Reconcile the dataset count discrepancy transparently.

Do not confuse disagreement with independently established malware ground truth.

The underlying outcome is classifier disagreement with the supplied reference label.

Reported eight-band retrospective results:

| Horizon | Resolved | Compatibility floor | Empirical information | Risk at floor |
|---|---:|---:|---:|---:|
| 15 s | 52.61% | 0.001045 | 0.001357 | 0.02342 |
| 30 s | 95.37% | 0.002012 | 0.002295 | 0.02635 |
| 60 s | 100% | 0.001136 | 0.001136 | 0.02728 |

The full reviewed-cohort disagreement rate is approximately 2.728%.

At 15 seconds:

- Resolved disagreement rate: approximately 2.342%.
- Full reviewed-cohort disagreement rate: approximately 2.728%.
- Absolute difference: approximately 0.386 percentage points.
- Relative underestimation: approximately 14.1%.
- Omitted information: approximately 0.00031 nats.

The observable share of empirical information is reportedly 77.1% at 15 seconds and 87.7% at 30 seconds.

The reported intervals at restored-data information are:

- 15 seconds: [0.02011, 0.02728].
- 30 seconds: [0.02561, 0.02728].
- 60 seconds: [0.02728, 0.02728].

Across the 72 overlapping replay comparisons:

- Eight reportedly contained the empirical risk at the compatibility floor.
- All 72 contained it at the restored-data empirical information budget.
- The maximum budget difference was reportedly 0.00464 nats.

Verify all values and grouping conditions.

Preserve the following limitations:

- Retrospective analysis.
- Selected reviewed cohort.
- Deliberation time used as a verification-delay proxy.
- Supplied reference labels are not independently verified here.
- Empirical information is calculated after restoring outcomes.
- The 72 comparisons overlap.
- Containment at restored-data information is a consistency check, not independent validation of that information budget.
- No prospective real-world coverage estimate is established.

The practical message is that even weak dependence involving unresolved outcomes can affect risk assessment near a stringent threshold.

### 5.6.11 — Cross-population borrowing and federated relevance

The existing cross-population experiment is particularly important for doctoral research alignment.

Reported comparison counts:

| Borrowing approach | Compatible comparisons | Introduced errors |
|---|---:|---:|
| Timing-profile substitution | 218 | 3 |
| Observable-law pooling | 237 | 60 |

The approximate introduced-error proportions are:

- 1.38% for substitution.
- 25.32% for pooling.

Additional reported facts:

- 280 comparisons per method.
- 62 incompatible substitution cases.
- 43 incompatible pooled-law cases.
- 88 cases in which the local interval itself missed the true risk under the selected budget.
- Identical-law controls agreed with the local result.

Verify:

- The cyclic pairing design.
- The exact substitution and pooling operations.
- The definition of an introduced error.
- Compatibility filtering.
- Which endpoints and probabilities are preserved.
- Which quantities differ between populations.
- How the local threshold is constructed.
- The distinction between introduced errors and existing local failures.

Do not interpret the two percentages as a direct paired superiority comparison across identical evaluation subsets.

Do not present either approach as a completed federated learning method.

The supported implication is that matching endpoint statistics or sharing a detection model does not automatically justify transferring verification information or pooling audit populations.

### 5.6.12 — Main and stress-test validity diagnostics

The inspected appendix reports:

- 32 sequential conditions.
- 29 conditions satisfying the cap at the tested resolution.
- 20 of those conditions with a population certificate.
- 15 of those 20 meeting the prespecified power criterion.
- No observed certificates for thresholds below the true risk in the main evaluation.

Verify the precise denominator and power criterion, including the confidence-interval convention.

For the stress evaluation, verify:

- Seven configurations.
- 500 streams per configuration.
- 3,500 condition-level evaluations.
- One empty confidence-region event under independence.
- One empty confidence-region event under high unresolvedness.
- Other reported failures and certification counts.
- One-sided 95% upper limits of 0.00946 or less.
- Design tolerance of 0.06 per condition.

Do not merge empty-confidence-region events, upper-bound violations and false certificates into a single undefined failure count.

Do not claim perfect empirical coverage merely because no false certificate was observed.

Empirical diagnostics support the implementation under evaluated conditions. They do not replace the theoretical guarantee.

### 5.6.13 — Numerical verification

Promote the most important existing numerical assurance evidence from Appendix A into the main manuscript when justified.

Reported evidence includes:

- 280 independent scalar population-solver comparison cases.
- Agreement on reported population states.
- Absolute upper-risk differences below 4.62 × 10⁻¹³.
- 54 nesting checks.
- 18 strict-gain checks.
- 120 confidence-limit comparison vectors.
- 30 sequential decision-logic hand cases.
- Six selected projection comparisons.
- A separate population solver using 100-digit precision.
- 128-bit Arb ball arithmetic in relevant numerical operations.

Inspect historical audits concerning floating-point discrepancies and verify how the current conservative implementation addresses them.

Do not restore previous claims that became obsolete after numerical safeguards were introduced.

Distinguish:

- Independent scalar-solver agreement.
- Confidence-limit verification.
- Decision-logic checks.
- Selected projection checks.
- Theoretical enclosure invariants.
- Formal verification of complete software, which has not automatically been established.

### 5.6.14 — Computational runtime and provenance

Reported timing environment:

- AMD Ryzen 5 7600.
- One available logical CPU.
- Single-threaded BLAS.
- Linux under WSL2.
- Python 3.13.12.
- NumPy 2.5.2.
- SciPy 1.17.1.
- python-flint 0.9.0.

Reported timings:

- Population construction and solution: median 0.250–0.292 ms.
- Balanced 500-case history generation, confidence updates and projection at K = 8: 0.664 s.
- Corresponding procedure at K = 128: 6.002 s.

Verify warm-up counts, repetitions, interquartile ranges and timed components.

Do not describe these measurements as deployment latency, per-packet inference time or demonstrated real-time IoT execution.

The broader benchmark includes history generation and depends on search termination.

Verify historical implementation provenance using actual commits, manifests, checksums and result artifacts.

Never assign the current Git HEAD to an experiment solely because the original producing commit is unavailable.

If provenance remains partially unrecoverable, state precisely what is known and unknown.

---

## 5.7 — Independent adversarial peer review

After completing the initial evidence and historical audits, perform an independent adversarial review.

Adopt the following perspectives:

- Mathematical statistician.
- Sequential inference specialist.
- Missing-data and partial-identification expert.
- IoT cybersecurity researcher.
- Federated learning researcher.
- Numerical verification specialist.
- Experimental methodology reviewer.
- Reproducibility reviewer.
- JRIE associate editor.
- Skeptical reviewer questioning originality and practical relevance.

Challenge the manuscript using the following questions:

- Is the problem genuinely important to reliable intelligent environments?
- Is the research contribution distinguishable from existing partial-identification methods?
- Does refinement create a genuinely new characterization or merely restate data processing?
- Is the impossibility result correctly formulated?
- Are all theorem assumptions sufficient?
- Is the first-order optimality result rigorously stated?
- Is theoretical power-one certification confused with the implemented procedure?
- Can ρ be chosen independently and defended?
- Does the model assume a known eligible population?
- Can informative enrollment invalidate the stated population interpretation?
- Are confidence guarantees correctly scoped?
- Can numerical early termination compromise the upper enclosure?
- Are claims of numerical assurance supported by the actual implementation?
- Are the comparators appropriate?
- Was exploratory population selection disclosed?
- Are negative and inconclusive results retained?
- Does the HITL-IoT analysis support its stated conclusions?
- Does the cross-population experiment justify the federated interpretation?
- Is explainability meaningfully addressed?
- Is there any unsupported scientific, practical or comparative claim?
- Could a reviewer reasonably recommend rejection because of an avoidable manuscript weakness?

Classify findings as critical, major, moderate or minor.

Each finding must include:

- Exact location.
- Quoted or summarized problematic content.
- Scientific reason.
- Supporting evidence.
- Severity.
- Proposed correction.
- Whether it can be resolved within scope.

Do not manufacture criticism or continuously invent subjective improvement opportunities.

---

## 5.8 — Strengthen discussion, practical interpretation and limitations

The discussion should synthesize what TrajCert establishes rather than repeatedly apologize for its scope.

Organize it around the existing scientific findings:

- Verification-record design and certifiability.
- Identification versus finite-sample estimation.
- Conservative computation.
- Practical IoT security assurance.
- Defensible information-budget selection.
- Local assurance after collaborative training.
- Scope, assumptions and threats to validity.

### Three sources of uncertainty

Make the distinction between:

**Identification uncertainty:** unresolved outcomes permit multiple compatible population risks. Collecting more observations of the same coarse record may not eliminate this uncertainty.

**Sampling uncertainty:** the observable law is estimated from finitely many matured cases.

**Computational uncertainty:** conservative numerical enclosures and incomplete optimization may prevent certification even when the underlying population is certifiable.

Use this distinction to make the method accessible to applied cybersecurity reviewers.

### Information-cap justification

Treat ρ as an externally justified sensitivity assumption.

Strengthen the existing historical-audit recommendations where necessary.

Explain:

- Why the cap cannot generally be identified from incomplete observations alone.
- How external completed audits may support plausible values.
- Why historical-to-current transfer requires justification.
- Why the compatibility floor is not automatically a valid cap.
- How to interpret a range of plausible sensitivity values.
- Why choosing the smallest cap that yields certification is unjustified.
- Why a common total-information cap matters for refinement.
- Why independently fixing the same residual budget across partitions removes the population refinement gain.

The current Section 8.2 already addresses much of this. Preserve valid material.

### Explainability for JRIE

Explicitly explain what makes a TrajCert certificate interpretable:

- Its defined target population.
- Observed resolved and unresolved counts.
- Recorded verification timing.
- The assumed information cap.
- The compatibility diagnostic.
- The maximum compatible risk.
- The conservative finite-sample enclosure.
- The comparison with the predefined risk threshold.

This provides an interpretable basis for a population-level reliability decision.

Do not equate this with explaining the features responsible for an individual malware prediction.

Do not claim that TrajCert supplies SHAP, LIME, feature attribution or detector-level explainability.

Position it as a statistical assurance method for deployed intelligent systems.

If JRIE's machine learning explainability requirement cannot be satisfied by this positioning, identify it as an editorial suitability risk rather than inventing an explainability experiment.

### Threats to validity

Consolidate unnecessary repeated qualifications where appropriate, but retain essential limitations adjacent to the claims they qualify.

In particular, address:

- Stable conditional observation law.
- Representative enrollment for the claimed population.
- Correct ascertainment of resolved outcomes.
- External justification of ρ.
- Fixed or properly controlled partitions.
- Numerical conservatism.
- Finite search budgets.
- Retrospective HITL-IoT replay.
- Unknown reference-label quality.
- Absence of prospective deployment.
- Absence of live federated validation.
- Exploratory selection of strong-contrast generating laws.
- Numerical KL-rate estimation limitations.
- Unknown class-denominator membership.
- Detector updates and distribution drift.
- Correlated observations.
- Manipulated verification times or poisoned records.
- Repeated decisions across clients and monitoring epochs.

Use precise conditional language.

Do not describe a valid model assumption as an avoidable flaw merely because it restricts generality.

### Conclusion

The conclusion should make the principal discoveries clear:

1. Verification timing can change the fundamental limits of population-risk certification.
2. TrajCert identifies the conditions under which finer records make certification attainable.
3. It characterizes optimal first-order sampling requirements.
4. Its operational procedure provides conditional time-uniform guarantees and conservative computational checks.
5. The existing simulations establish both timing benefits and finite-sample trade-offs.
6. The retrospective IoT analysis illustrates sensitivity to informative verification.
7. The framework complements collaborative intrusion and malware detection through local reliability assurance.

End with the scientific implication of verification-record design for dependable IoT security.

Do not end exclusively with limitations or a generic list of future work.

---

## 5.9 — JRIE positioning and official submission compliance

Read and verify the current official journal requirements at execution time.

Official sources:

```text
https://link.springer.com/journal/40860/submission-guidelines

https://link.springer.com/journal/40860/aims-and-scope

https://link.springer.com/journal/40860/how-to-publish-with-us
```

Also examine relevant linked editorial policies, ethics instructions and the submission checklist.

The guidelines verified during preparation of these instructions establish the following requirements and recommendations.

| Requirement | JRIE expectation |
|---|---|
| Manuscript length | 12–40 pages in two-column format |
| Abstract | 150–250 words |
| Keywords | 4–6 |
| Review model | Single-blind |
| Email addresses | Institutional addresses mandatory |
| ORCID | Recommended |
| Template | Springer Nature LaTeX template, preferably `iicol` |
| Source files | Complete editable sources and compiled PDF |
| Headings | Decimal numbering, maximum three levels |
| Citations | Numbered square-bracket citations |
| Tables and figures | Consecutive numerical citation order |
| Data availability | Mandatory for original research |
| Author contributions | Required submission-interface information |
| Competing interests | Required declaration and interface information |
| Publishing model | Hybrid; subscription route available without an APC |
| Machine learning | Explainability is an important editorial criterion |

Reverify these requirements against the live official instructions.

Do not import page limits, reference limits, formatting or declaration requirements from unrelated publishers.

Do not expand the manuscript simply because the journal permits up to 40 pages.

Retain the current JRIE template unless an actual compliance issue requires a correction.

### Journal fit

Position TrajCert within JRIE's interests in:

- Reliable intelligent environments.
- Deployment and maintenance.
- Security.
- Safety.
- Testing and validation.
- Mathematical and statistical assurance.
- Interpretability of reliability decisions.
- Dependable IoT systems.

Ensure the introduction and discussion communicate why this theoretical contribution matters for deployed intelligent environments.

Do not turn the paper into a generic statistics article disconnected from IoT intrusion detection.

### Submission package

Verify that the final submission source dependencies are complete, including:

- Main LaTeX file.
- Included section files.
- Bibliography.
- Relevant style files.
- Figures.
- Supplementary material, if actually required.
- Compiled PDF.

Prepare a submission inventory.

Do not actually submit the paper, select a publication license, incur publication fees or make decisions on behalf of the coauthors.

---

## 5.10 — Author and administrative information

Preserve the current author order unless the authors explicitly authorize a change.

The inspected manuscript lists:

1. Salaheddine Naslouby.
2. Mohamed Lachgar.
3. Hamid Hrimech.

Verify institutional affiliations and emails.

**Salaheddine Naslouby**

LAMSAD Laboratory, National School of Applied Sciences, Hassan First University, Berrechid, Morocco.

```text
naslouby.salaheddine5576.doc@uhp.ac.ma
```

**Mohamed Lachgar**

L2IS Laboratory, Higher Normal School, Cadi Ayyad University, Marrakech, Morocco.

```text
m.lachgar@uca.ac.ma
```

**Hamid Hrimech**

LAMSAD Laboratory, National School of Applied Sciences, Hassan First University, Berrechid, Morocco.

```text
hamid.hrimech@uhp.ac.ma
```

Do not invent ORCID identifiers, departments, institutional addresses or other author information.

Verify the correspondence designation.

### Protected administrative statements

Preserve the following statements when factually accurate and approved by the authors.

**Funding**

This research received no external funding.

**Competing interests**

The authors declare no competing interests.

**Author contributions**

All authors contributed to the conceptualization and development of the study. Salaheddine Naslouby led the methodological development, mathematical analysis, experimental evaluation, and manuscript preparation. Mohamed Lachgar and Hamid Hrimech contributed to the scientific development, methodological discussion, interpretation of the results, and manuscript revision.

The author-contribution statement has previously been inserted pending supervisor confirmation.

Do not treat its inclusion as proof that the coauthors have approved it.

Do not invent new authorship contributions.

### Data and code availability

The current manuscript's combined availability section provides:

```text
https://github.com/naslouby-salahe/TrajCert
```

A bare repository URL may not sufficiently describe data availability.

Verify:

- Repository accessibility.
- Actual availability of implementation and supporting artifacts.
- Which experimental results are available.
- Which materials are local-only.
- Whether an archival release, DOI or verified commit exists.
- Dataset citation and reuse conditions.
- Appropriate access instructions.

The HITL-IoT dataset is currently associated with:

```text
https://doi.org/10.5281/zenodo.17862334
```

Verify its bibliographic record and reuse terms.

Provide an accurate data availability statement explaining how the data supporting the manuscript can be accessed.

Separate code availability if this improves compliance or clarity.

Do not claim that every supporting artifact is publicly accessible without verifying it.

Do not create an archive, public release or repository upload without authorization.

### Ethics and disclosure compliance

Examine the applicability of:

- Research ethics.
- Existing public human-in-the-loop dataset reuse.
- Participant privacy.
- Dataset licensing.
- Required author approvals.
- Competing interests.
- Funding.
- Publication originality.
- Publisher disclosure policies.

Do not invent ethical approval numbers, exemptions or consent procedures.

Do not add unnecessary optional disclosure statements.

However, comply with applicable mandatory publisher requirements. Distinguish ordinary copyediting from substantive content generation under the actual Springer Nature policy. If author confirmation is required to establish the correct declaration, record it as an outstanding submission action.

---

## 5.11 — Complete reference and citation integrity audit

Audit every current reference and every in-text citation.

Verify:

- Publication existence.
- Author names.
- Title.
- Year.
- Venue.
- Volume and issue.
- Page range or article identifier.
- DOI.
- URL.
- Publication status.
- Citation relevance.
- Claim attribution.
- Retractions or major corrections where applicable.
- Duplicate records.
- Unused entries.
- Missing citations.
- Bibliography style.
- Local reference availability.

Use authoritative publisher records, DOI metadata, conference proceedings and original publications.

Do not rely solely on search-result summaries.

### Specific recent preprints

The inspected manuscript discusses:

- Agrawal, Ram and Ramdas — arXiv:2504.19952v3.
- Ramdas — arXiv:2609.05752v2.
- Wang — arXiv:2610.24345v1.
- Skiredj, Skiredj and El Fallah Seghrouchni — arXiv:2611.07567v1.

Verify all four independently.

Establish their exact titles, authors, publication status, versions and scientific relevance.

JRIE's published-reference policy must govern their treatment.

If a work remains unpublished and the applicable guideline requires inline treatment, retain an appropriate verified inline citation.

If it has been published or accepted, use a properly verified bibliography entry.

Do not blindly convert unpublished works into numbered entries because an earlier audit suggested it.

Do not remove important closely related literature merely to make TrajCert appear more original.

### Specific metadata checks

For the Zhang et al. PMLR reference:

```text
https://proceedings.mlr.press/v306/zhang26g.html
```

The official proceedings record was verified as listing pages 154241–154262.

Preserve that range unless authoritative newer evidence establishes a correction.

For the Islam et al. JRIE reference, verify the DOI and ensure any apparent whitespace is not an actual malformed URL.

Check the current references associated with JRIE research, including uncertainty-aware intrusion detection, distributed IoT learning and infrastructure reliability.

Use them only where scientifically relevant.

Do not add citations to the target journal solely to increase its citation count.

### Local reference collection

Inspect the existing organization of downloaded papers.

For every cited reference, record:

- Citation key.
- Verified bibliographic identity.
- Local file path.
- Relevant publication version.
- Availability status.

Download missing lawfully accessible references where necessary.

Avoid duplicate downloads and unnecessary restructuring.

Do not bypass paywalls or access restrictions.

If a reference cannot be legally obtained, record the limitation and use authoritative accessible metadata where sufficient.

---

## 5.12 — Surgical correction campaign

After completing the audits, consolidate all findings into one prioritized correction manifest.

Deduplicate overlapping findings from:

- The initial-paper review.
- Recent critical audits.
- Existing repository audits.
- Mathematical verification.
- Numerical traceability.
- JRIE compliance.
- The adversarial review.
- Editorial review.

Prioritize corrections as follows:

1. Scientific and mathematical correctness.
2. Numerical integrity.
3. Unsupported or misleading claims.
4. Publication and ethics compliance.
5. Previous reviewer concerns.
6. Novelty and added-value presentation.
7. Doctoral research alignment.
8. Accessibility and readability.
9. Editorial quality.
10. Formatting.

Use the smallest scientifically adequate intervention.

Preferred order:

- Word or terminology correction.
- Phrase correction.
- Sentence correction.
- Paragraph correction.
- Local structural adjustment.
- Subsection restructuring.
- Larger section restructuring only when necessary.

Every meaningful correction must record:

- Stable correction ID.
- Associated finding IDs.
- Source file.
- Exact location.
- Original content.
- Revised content.
- Reason.
- Supporting evidence.
- Verification status.

Do not modify scientifically correct, satisfactory passages just to create a larger visible diff.

However, do not retain a weak or incorrect passage solely because it was previously revised.

---

## 5.13 — Academic writing, terminology and editorial quality

Review the complete manuscript for natural, mature, precise and confident academic writing.

Correct:

- Awkward sentence structures.
- Ambiguous pronouns.
- Broken logical transitions.
- Inconsistent terminology.
- Unnecessarily complicated sentences.
- Excessive passive constructions.
- Repeated explanations.
- Defensive wording.
- Promotional claims.
- Unsupported certainty.
- Excessive hedging.
- Unnatural scientific phrasing.
- Inconsistent singular and plural terminology.

Remove first-person authorial pronouns throughout the manuscript, including:

- We.
- Our.
- Ours.
- Us.
- Ourselves.
- I.
- My.
- Me.
- Mine.
- Myself.

Use natural alternatives rather than repetitive substitutions such as “the present study” in every sentence.

Do not modify legitimate quotation content, reference titles, mathematical symbols, author names or unrelated protected material.

Preserve consistent distinctions between:

- Intrusion detection and malware detection.
- Detection error and classifier disagreement.
- Population risk and observed resolved-case risk.
- Certification and classification.
- Identifiability and estimability.
- Compatibility and validity.
- Population feasibility and finite-sample performance.
- Information gain and prediction accuracy.
- Relative improvement and percentage-point improvement.
- Optimal sampling cost and measured stopping times.
- Conservative bounds and numerical estimates.

Avoid unnecessary defensive repetition, but never remove scientifically necessary qualifications.

All modified prose must undergo direct scientific and editorial validation before being accepted.

---

## 5.14 — Comprehensive regression audit

After applying corrections, independently compare the revised manuscript against:

- The protected Phase 5 baseline.
- The previous manuscript history.
- The correction manifest.
- Existing experimental evidence.
- Numerical ledgers.
- Original proofs.
- Previous reviewer remarks.
- JRIE requirements.

Use Git diff throughout.

Verify that:

- No valid theorem was weakened accidentally.
- No assumption was removed unintentionally.
- No inequality was reversed.
- No equation was corrupted.
- No symbol changed meaning.
- No numerical result changed without justification.
- No unsupported experimental interpretation appeared.
- No method description diverged from the implementation.
- No reference was accidentally lost.
- No citation was moved away from the claim it supports.
- No earlier reviewer correction was reversed.
- No previously unsupported numerical claim reappeared.
- No administrative statement changed unintentionally.
- No first-person authorial pronouns remain.
- No valid limitations disappeared.
- No new unnecessary defensive wording was introduced.
- No unrelated manuscript section was rewritten without justification.
- No experimental source, dataset, configuration or result file was modified.

Examine the meaning of changes, not merely the textual differences.

Reconcile every substantive modification with a finding or justified improvement.

---

## 5.15 — Independent second adversarial review

Conduct a fresh review of the revised manuscript as though it were being submitted for the first time.

Where practical, use a separate reviewer agent that has not participated in manuscript editing.

Assess:

- Scientific integrity.
- Mathematical validity.
- Strength of novelty.
- Empirical interpretation.
- Reproducibility.
- Numerical reliability.
- JRIE scope alignment.
- Explainability of certification decisions.
- Doctoral research alignment.
- Accessibility to applied reviewers.
- Remaining rejection risks.
- Resolution of previous reviewer concerns.
- Regressions introduced by recent corrections.

Do not simply reread the first review and mark its findings completed.

If the second review identifies concrete new issues, return to the relevant correction and verification stages.

Use controlled iteration.

Stop when all critical and major manuscript-resolvable findings have been addressed and remaining findings are either minor, subjective or outside the authorized scope.

Do not continue indefinitely in pursuit of stylistic perfection.

---

## 5.16 — Compilation, layout and visual verification

Compile the authoritative manuscript using the existing appropriate LaTeX toolchain.

The final compiled output must remain:

```text
/home/naslouby/Projects/TrajCert/paper/main.pdf
```

Verify:

- Successful clean compilation.
- No undefined citations.
- No undefined cross-references.
- No broken LaTeX commands.
- Correct bibliography generation.
- Correct theorem numbering.
- Correct equation numbering.
- Correct table and figure numbering.
- Consistent appendix references.
- Appropriate heading hierarchy.
- Mathematical rendering.
- Font consistency.
- Figure readability.
- Table readability.
- Caption quality.
- Correct margins.
- Two-column alignment.
- Float placement.
- Page breaks.
- Overfull boxes affecting appearance.
- Unnecessary blank areas.
- Clipped figure labels.
- Overlapping text.
- DOI and URL rendering.
- Embedded fonts.
- JRIE page-limit compliance.
- Abstract and keyword compliance.

Visually inspect every rendered page.

Do not rely exclusively on compilation logs or PDF text extraction.

Pay particular attention to:

- Title and author block.
- Figure 1 conceptual architecture.
- The moved notation table, if applicable.
- Theorem 5.3.
- Long mathematical expressions.
- Figure 2 diagnostic gates.
- Figure 3 information profiles.
- Figure 4 sequential results.
- HITL-IoT tables.
- Appendix tables.
- Numerical verification discussion.
- Statements and Declarations.
- Bibliography formatting.

Compare final rendered pages with the protected baseline where appropriate.

Ensure that changes have not introduced regressions in previously correct figures, mathematical formatting or pagination.

Preserve existing experimental graphics and their underlying evidence.

---

## 5.17 — Final submission-readiness assessment

Produce a comprehensive evidence-based final report at:

```text
paper/audits/jrie/phase5/final/submission_readiness.md
```

Include the following sections.

### A. Manuscript summary

- Initial manuscript version.
- Final manuscript version.
- Initial and final page counts.
- Initial and final reference counts.
- Initial and final figure and table counts.
- Compilation status.
- Final authoritative paths.

### B. Scientific integrity

- Critical, major, moderate and minor findings.
- Mathematical corrections.
- Numerical verification results.
- Methodological verification.
- Remaining limitations.

### C. Previous review resolution

For each original review concern, provide:

- Finding identifier.
- Initial status.
- Final status.
- Corrected location.
- Supporting evidence.
- Remaining action, if applicable.

### D. Contribution improvements

Explain specifically how the revision strengthens:

- Sharp identification.
- Timing refinement.
- The fundamental certification boundary.
- Optimal sampling-cost characterization.
- Conservative operational certification.
- Numerical reliability.
- Practical IoT relevance.
- Collaborative and federated deployment relevance.

### E. Publication compliance

Report every JRIE requirement as:

- Compliant.
- Corrected.
- Not applicable.
- Author confirmation required.
- Unresolved.

### F. Reproducibility and references

Summarize:

- Verified numerical claims.
- Verified references.
- Local reference availability.
- Experimental provenance.
- Protected-file checksum verification.
- Any remaining evidence gaps.

### G. Regression and visual verification

Report:

- Final Git diff scope.
- Modified manuscript files.
- Correction counts.
- Unchanged protected experimental files.
- Compilation results.
- Number of pages visually inspected.
- Remaining warnings.

### H. Outstanding author actions

Identify only genuine actions that cannot be completed independently, such as:

- Coauthor approval.
- Author-contribution confirmation.
- ORCID confirmation.
- Required ethics or disclosure confirmation.
- Public repository release authorization.
- Unresolved provenance limitations.
- Journal-specific submission-interface declarations.

### I. Final decision

Select exactly one status:

**READY FOR SUBMISSION**

**READY FOR SUBMISSION WITH MINOR NON-BLOCKING REMARKS**

**CONDITIONAL READINESS — AUTHOR ACTION REQUIRED**

**NOT READY FOR SUBMISSION**

Justify the status with evidence.

Do not declare submission readiness merely because the workflow stages were executed.

Do not fabricate an acceptance probability or guarantee publication.

---

# Permanent execution requirements

## A. Idempotence and interruption recovery

The entire campaign must tolerate:

- Agent quota exhaustion.
- Conversation termination.
- Agent replacement.
- Model replacement.
- Computer restarts.
- Temporary tool failures.
- Interrupted operations.
- Temporary external-reference access failures.

Maintain persistent stage and task statuses:

- PENDING.
- IN PROGRESS.
- COMPLETED.
- VERIFIED.
- BLOCKED.
- NOT APPLICABLE.

Every audit finding and correction must have a stable identifier.

Before resuming:

1. Reload the execution manifest.
2. Inspect the actual working tree.
3. Reconcile recorded status with existing files.
4. Validate previously completed outputs.
5. Identify interrupted or partially completed operations.
6. Resume from the earliest genuinely incomplete task.

Do not restart the entire campaign after an interruption.

Do not reapply completed corrections.

Do not overwrite verified material.

Do not repeat completed reference downloads or duplicate audit records.

A replacement agent must be able to continue from the persistent repository records without relying on conversation memory.

## B. Git discipline

Use Git as the primary mechanism for traceability and regression detection.

Preserve:

- The existing baseline.
- Unrelated user modifications.
- Existing experimental artifacts.
- Previously verified manuscript corrections.

Inspect diffs regularly.

Use meaningful local checkpoint commits when compatible with repository-specific instructions and existing author restrictions. Otherwise, use recoverable file snapshots and recorded Git-state checkpoints.

Do not:

- Commit unrelated user changes.
- Add artificial coauthor metadata.
- Use destructive Git operations.
- Discard existing uncommitted work.
- Rewrite Git history.
- Push remotely without authorization.

Verify the cumulative manuscript diff against the actual protected baseline.

Check protected experimental file checksums at initialization and completion.

The final report must explicitly establish that no experimental code, dataset, configuration or result artifact was changed.

## C. Parallel execution and efficiency

Parallelize independent read-only tasks where practical:

- Mathematical audit.
- Numerical evidence traceability.
- Previous review reconciliation.
- Bibliography verification.
- JRIE compliance.
- Scientific positioning.
- Editorial assessment.

Do not allow multiple agents to modify the same manuscript source concurrently.

Use one authoritative editing process and one consolidated correction manifest.

Avoid redundant reviews, uncontrolled rewriting and unnecessary temporary files.

## D. Progress reporting

While execution is active, provide a concise progress report approximately every 20 minutes.

Use a status table with:

| Stage | Status | Main findings | Next action |
|---|---|---|---|

Also report:

- Completed stages.
- Pending stages.
- Critical and major findings.
- Corrections applied.
- Initial-review remarks resolved.
- Numerical claims verified.
- References verified.
- Current blockers.
- Latest checkpoint.
- Next execution priorities.

Progress records must remain persistent after agent interruption or replacement.

## E. Quality priority hierarchy

Apply the following priorities in descending order:

1. Scientific integrity.
2. Mathematical correctness.
3. Numerical correctness.
4. Faithful description of the actual research.
5. Publication ethics and compliance.
6. Resolution of legitimate reviewer concerns.
7. Visibility of genuine scientific contributions.
8. JRIE positioning.
9. Doctoral research alignment.
10. Natural and confident academic writing.
11. Preservation of satisfactory existing prose.
12. Minimal necessary modifications.
13. Visual and formatting quality.
14. Execution efficiency.

A lower-priority objective must never compromise a higher-priority objective.

---

# Final acceptance criteria

Phase 5 is complete only when:

- The authoritative current manuscript has been identified and preserved.
- All available relevant historical audits have been examined.
- Every initial-paper reviewer remark has been individually reconciled.
- The recent critical audit findings have been addressed or explicitly justified.
- The introduction's incorrect verification-probability implication has been corrected if present.
- Theorem 5.3's support assumptions and optimality wording have been verified and corrected.
- All theorem statements and proofs are mathematically consistent.
- Every important numerical claim has traceable supporting evidence or is appropriately corrected.
- The theoretical and implemented certification procedures are clearly distinguished.
- Numerical assurance claims match existing verification evidence.
- The strongest scientific contributions are visible throughout the manuscript.
- The certification-feasibility boundary is clearly communicated.
- The information-budget assumption is defensible and correctly interpreted.
- The matched control and unfavorable results remain accurately presented.
- The HITL-IoT application is correctly scoped.
- The cross-population evaluation supports an honest federated deployment interpretation.
- TrajCert is clearly connected to collaborative malware detection in IoT networks.
- No unimplemented federated or prospective deployment claims have been introduced.
- No first-person authorial pronouns remain.
- All references and citations have been audited.
- JRIE-specific requirements are satisfied or explicitly flagged.
- Administrative statements remain accurate.
- The manuscript successfully compiles.
- Every page has been visually inspected.
- The independent second adversarial review has been completed.
- The final regression audit has been passed.
- No prohibited research modifications have occurred.
- All meaningful changes are traceable.
- Outstanding author actions are clearly identified.
- The final readiness status is supported by evidence.

The ultimate objective is not to make TrajCert appear stronger than the research supports.

The objective is to ensure that the manuscript communicates the full strength of what TrajCert genuinely establishes: when incomplete verification fundamentally prevents security assurance, when additional timing information changes that outcome, and how conservative sequential certification can support reliable IoT intrusion detection, including collaboratively trained detection systems.

Execute Phase 5 thoroughly, preserve the scientific integrity of the project, and produce the strongest defensible JRIE submission without restarting the research.
