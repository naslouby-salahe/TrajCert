# Clean build · VERIFIED

From paper, latexmk 4.83 with local latexmkrc and TeX Live pdfLaTeX, BibTeX and sn-basic.bst. Command text follows.

    latexmk -gg -interaction=nonstopmode -halt-on-error main.tex
    qpdf --check main.pdf
    pdffonts main.pdf
    python3 audits/jrie/phase5/audits/bibliography_check.py

The full rebuild produced 26 pages and 38 bibliography items. No errors, undefined references, unresolved citations, BibTeX warnings, overfull boxes or unembedded fonts. There were 48 underfull horizontal and 25 vertical diagnostics versus 72 total at entry. All 42 external bibliography and preprint destinations passed. The clean-room build of the 16 input files from submission_inventory.sha256 in an empty temporary directory reproduced all 26 inspected page PNG hashes at Poppler scale-to 1030. The seventeenth inventory entry is the compiled PDF. Separate upload artwork in final matches each linked experimental figure byte for byte. No additional source dependency was required beyond installed TeX packages.

TeXcount text-only words 11,881 to 11,872, headers 191 to 195, captions and other external text 393 each. Weighted TeXcount sums 13,100 and 13,129 include mathematics. Abstract words by whitespace 248 to 229. Six keywords unchanged. The 10 active TeX files include eight direct inputs plus sections/threshold.tex from inference. Baseline inventory and master source identify theorem styles, class and declaration order. Initial and final PDF fingerprints are in baseline/manuscript.sha256 and verification/submission_inventory.sha256. PDF metadata timestamps can change after recompilation. For visual checks compare the rendered pages in page-number order using pages.sha256, whose temporary filenames identify render order.
