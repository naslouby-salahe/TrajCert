# TrajCert manuscript

Run from this directory under Linux or WSL with TeX Live, latexmk, pdfLaTeX and BibTeX. The validated installation is TeX Live 2023 (Debian). Use the supplied latexmkrc so that TeX and BibTeX find the unmodified Springer files in template/.

```sh
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

The entry point is main.tex. The build creates main.pdf and refreshes main.bbl. To force a rebuild use the same command with -g. Dependencies include fix-cm, fontenc, Latin Modern, microtype, graphicx, booktabs, amsmath, amssymb, TikZ (arrows.meta, positioning and fit), cite, xurl and hyperref. On systems that disable rc files, export TEXINPUTS=./template//: and BSTINPUTS=./template//: before compiling. No research script, dataset, network connection or shell escape is needed.

## Before submission

Read audits/final_report.md and confirm all declarations. Supply the PDF and editable sources, including main.tex, sections, the two figures, references.bib, main.bbl and template assets. Preserve paths, or place the three template files beside main.tex in the upload if the service ignores rc files. Check the submission preview. The plot sources are protected Matplotlib 3.10.3 PDFs. Figures 1 and 2 are embedded TikZ. If separate numbered files are required, map information_profile.pdf to Fig3.pdf and certification_power.pdf to Fig4.pdf in upload packaging and adjust the upload paths accordingly. No supplementary manuscript is required for this build. Exclude the private reading library, audits, scripts and transient build files.

## Recovery

Read audits/CAMPAIGN_STATE.md and progress.json. Compare hashes before acting. Baseline content is recoverable by Git object, with additional pre-migration changes in the audit patch. From paper/, python3 -B audits/verify.py pdf checks against the original local checkout including ignored research outputs and reading copies. These checks are independent of LaTeX compilation.
