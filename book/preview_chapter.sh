#!/usr/bin/env bash
# Compile one chapter on its own and render its pages as PNG, without touching main.pdf.
#   bash book/preview_chapter.sh 05_single          -> book/_preview/05_single/preview.pdf + p-NN.png
#   bash book/preview_chapter.sh 05_single 110      -> PNG resolution (dpi), default 80
# Uses the shared numbers.tex (run `python book/build_numbers.py` after build_figures.py).
set -euo pipefail
CH=${1:?chapter file stem, e.g. 05_single}
DPI=${2:-80}
BOOK="$(cd "$(dirname "$0")" && pwd)"
OUT="$BOOK/_preview/$CH"
mkdir -p "$OUT"
python3 - "$BOOK" "$CH" "$OUT" <<'EOF'
import pathlib, sys, re
book, ch, out = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3])
main = (book / "main.tex").read_text()
head = main[: main.index("\\begin{document}")]
body = ("\\begin{document}\n\\mainmatter\n"
        + "".join(f"\\input{{chapters/{c}}}\n" for c in ch.split(","))
        + "\\backmatter\n\\fcbibliography\n\\end{document}\n")
(book / f"_preview_{ch.replace(',', '_')}.tex").write_text(head + body)
EOF
cd "$BOOK"
JOB="_preview_${CH//,/_}"
timeout 900 latexmk -xelatex -interaction=nonstopmode -halt-on-error -outdir="$OUT" "$JOB.tex" > "$OUT/latex.log" 2>&1 || {
  echo "LaTeX failed; first errors:"; grep -n "^!" -A4 "$OUT/$JOB.log" | head -30; rm -f "$JOB.tex"; exit 1; }
rm -f "$JOB.tex"
mv -f "$OUT/$JOB.pdf" "$OUT/preview.pdf"
rm -f "$OUT"/p-*.png
pdftoppm -r "$DPI" -png "$OUT/preview.pdf" "$OUT/p"
echo "pages: $(pdfinfo "$OUT/preview.pdf" | awk '/Pages/{print $2}')  ->  $OUT/preview.pdf, $OUT/p-*.png"
grep -c "undefined" "$OUT/$JOB.log" | sed 's/^/undefined-warnings: /'
grep -o "??[a-z0-9_]*" "$OUT/$JOB.log" | sort -u | head -5 || true
