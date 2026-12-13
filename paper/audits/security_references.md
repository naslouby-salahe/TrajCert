# Security and risk-monitoring literature, 13 December 2026

P05 search and P06 verification VALIDATED. All nine additions are published papers. Two are in IJIS. Two have a current section editor or board member as coauthor, including one of those IJIS papers. Four are dated 2026, three 2025, one 2024 and one 2022 by proceedings or volume year. The registry in security_manifest.json gives persistent identifiers, retrieval URLs, versions, page counts and SHA-256 digests. Nine files passed PDF header, Poppler page count, text extraction and content checks. The repository ignores local reference PDFs. These are reading copies for local use.

## Discovery and exclusions

Searches prioritized 2026 and also covered 2024–25 and earlier foundations. Queries combined federated intrusion detection, IoT, non-IID, client personalization, malware classification, monitoring, incident investigation time, delayed labels, selective verification, incomplete ground truth, false alarms, trust, evidence transfer, post-deployment monitoring, uncertainty, partial identification and sequential risk. Searches included Springer IJIS and other journals, IEEE, ACM, USENIX, Elsevier, PMLR, author publication lists and institutional copies. Prior statistical foundations have their own audit. These targeted searches establish context and do not establish priority by absence.

Checked https://link.springer.com/journal/10207/editorial-board and looked for recent work involving Sokratis Katsikas (critical infrastructure), Weizhi Meng (collaborative intrusion detection), Nikolaos Pitropakis and Savio Sciancalepore (network and IoT security), Francesco Mercaldo (malware), Mauro Conti (transfer across networks), Hervé Debar and Magnus Almgren (intrusion detection). Membership alone carries no scientific weight. No reviewer assignments were inferred.

* Meng's publication list at https://wzmeng.github.io/homepage/publication.html includes can-sleuth (IJIS 24, 193) and 2026 work on input context for CAN intrusion detection. Dataset capability and bus-specific inputs are more distant from the question of trusting reports than the retained survey. Automotive detection would add an unrelated domain.
* Mercaldo's 2026 federated mobile malware paper directly supplies a heterogeneous training design. A generic IoT explainability comparison would duplicate the detection context without addressing verification.
* Screening of IJIS papers on adversarial evasion (10.1007/s10207-026-01299-x), campaign reconstruction (10.1007/s10207-026-01254-w), general AI risk methodology (10.1007/s10207-026-01271-9) and generative intrusion detection (10.1007/s10207-026-01361-8) did not identify a need for an evasion, attack reconstruction, organizational risk or generative-model claim.
* The Cross-evaluation of Machine Learning-based Network Intrusion Detection Systems concerns detector transfer. The manuscript instead examines the transfer of verification information. The Delft PDF request also returned 403. WeiDetect concerns poisoning defenses, outside the present threat assumptions. FedPGO would duplicate the personalization example. General reviews of industrial-control datasets and additional papers on robust aggregation were screened out for the same focus on evaluation resources or training rather than adjudication.

## Checks on the revised citations

For the seven DOI-bearing papers, author order, title, venue, volume or proceedings, issue where assigned, pagination or article number, status and year were checked against Crossref DOI records and publication text. For the other two, publisher proceedings metadata and PDFs were used. All citations use the published record. No superseding version was identified. The source locations below were inspected in the complete documents. Claims in the introduction and related work were checked against these passages.

| Key and location | Evidence and scope |
|---|---|
| yang2024, introduction | USENIX p. 1530 gives a maximum of 253 days for post-attack investigation in the subset of 28 attacks with timing data after 2016. The evidence concerns incidents at one centre. It cannot determine the missingness mechanism in a separate review cohort. |
| holubenko2025, introduction and related work | Sections 3.4.3 and 4.2, Table 9, describe combining local models and evaluating on Linux host data. Online 30 October 2024, assigned to 2025 volume 24, issue 1. |
| li2022, related work | The trust-management module, feedback aggregation and trust-model descriptions explain peer trust and use of reports. The IEEE volume is 2022 despite the 2021 DOI string. |
| ciaramella2026, related work | Figure 4 and the adjacent experimental setup show simulated heterogeneous partitions of Android applications among 20 clients. Published 28 May 2026. |
| oladele2026, related work | The two-stage model in Section 3 and personalization objective specify local fine-tuning on benign data. Official open PDF was available on the publisher asset host. Published 29 January 2026. |
| botacin2025, related work | Section 5.5 and Figure 12 of the author copy compare label availability for drift detection in malware pipelines. The volume is January 2025 despite the 2024 DOI string. |
| alotaibi2025, related work | Sections 2 and 4, Figures 4 and 5 address training with noisy labels including those based on antivirus reports. The paper supplies no correction for errors in the IoT reference labels. ACM proceedings dated 19 November 2025. |
| ahmed2026, related work | Page 9 reports predicted perfect target accuracy for a model with zero recall on all six tested attack families in a cross-year benchmark. Published 8 October 2026. |
| zhang2026, related work | Equations 3–7 and the prediction-powered monitoring procedure define an excess-risk alarm relative to a source risk using labeled data and predictions on unlabeled examples. PMLR volume 306 gives the proceedings date as 29 September 2026. |
