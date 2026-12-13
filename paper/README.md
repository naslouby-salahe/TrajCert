# TrajCert manuscript for the Journal of Reliable Intelligent Environments

The canonical files are main.tex and main.pdf. Run the following from paper/ using TeX Live with pdfLaTeX, BibTeX and latexmk. The local latexmkrc locates the two unchanged Springer Nature files in template/.

~~~sh
latexmk -pdf -g -interaction=nonstopmode -halt-on-error main.tex
~~~

For installations that ignore rc files, set TEXINPUTS=./template//: and BSTINPUTS=./template//: in the shell. The build needs the class dependencies, graphicx, booktabs, amsmath, amssymb, amsthm, microtype, TikZ with arrows.meta, positioning and fit, orcidlink, xurl and flushend. It requires no research execution, data access, network or shell escape. A rebuild updates main.pdf and main.bbl and requires renewed verification. Never use the research scripts to build the paper.

## Submission materials

Read audits/jrie/finalization/final_report.md first. Supply the PDF and editable main.tex, sections/, figures/, references.bib, main.bbl, latexmkrc and both files in template/. If the submission service ignores latexmkrc, place the class and style beside main.tex in the submission copy. Figures 1 and 2 use embedded TikZ. The two vector PDFs are Figures 3 and 4. Check the service preview. Exclude audits, scripts, reading copies and transient build files. No submission is authorized.

## Recovery

Read audits/jrie/finalization/STATE.md and the adjacent progress.json. Compare the listed hashes and Git worktree first. Resume only invalidated or unfinished checks. Preserve both the scientific and manuscript baselines. Use library.json for the active reading copies and removed.json for past exclusions. The parent JRIE records describe the earlier migration.
