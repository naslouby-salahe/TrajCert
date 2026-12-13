# TrajCert manuscript for the Journal of Reliable Intelligent Environments

The canonical files are main.tex and main.pdf. Run the following from paper/ using TeX Live with pdfLaTeX, BibTeX and latexmk. The local latexmkrc locates the two unchanged Springer Nature files in template/.

~~~sh
latexmk -pdf -g -interaction=nonstopmode -halt-on-error main.tex
~~~

For installations that ignore rc files, set TEXINPUTS=./template//: and BSTINPUTS=./template//: in the shell. The build needs the class dependencies, graphicx, booktabs, amsmath, amssymb, amsthm, microtype, TikZ with arrows.meta, positioning and fit, orcidlink, xurl and flushend. It requires no research execution, data access, network or shell escape. A rebuild updates main.pdf and main.bbl and requires renewed verification. Never use the research scripts to build the paper.

## Submission materials

Read audits/jrie/final_report.md first. Supply the PDF and editable main.tex, sections/, figures/, references.bib, main.bbl, latexmkrc and both files in template/. If the submission service ignores latexmkrc, place the class and style beside main.tex in the submission copy. Figures 1 and 2 use embedded TikZ. The two vector PDFs are Figures 3 and 4. Check the service preview. Exclude audits, scripts, reading copies and transient build files. No submission is authorized.

## Recovery

Read audits/jrie/CAMPAIGN_STATE.md and progress.json. Check the hashes and the Git worktree before making changes. The parent audit files record an earlier journal campaign. The current checks and recovery instructions are in audits/jrie/. Never overwrite the historical baselines.
