# ============================================================
#  latexmk - GLOBAL configuration
# ============================================================
# Only values shared by every project belong here.
# Each project can override them in its own .latexmkrc:
# latexmk reads ~/.latexmkrc first and <project>/.latexmkrc afterwards.

$pdf_mode = 1;
$out_dir  = 'build';

# Default engine: xelatex.
$pdflatex = 'xelatex -synctex=1 -interaction=nonstopmode -file-line-error %O %S';

$force_mode = 1;

# --- Bibliography ---
# $bibtex is intentionally not set, so latexmk chooses on its own:
#   - biber  if the document produces <base>.bcf (biblatex)
#   - bibtex otherwise (natbib / classic \bibliography)
# We only give the local biber priority if it exists, because the
# TeX Live 2025 one is broken on macOS 27 (lipo syntax change).
if (-x "$ENV{HOME}/.local/bin/biber") {
    $biber = "$ENV{HOME}/.local/bin/biber %O %S";
}

# Do not change directory into build/ when running bibtex.
# With -outdir, latexmk adds the project folder to BIBINPUTS so
# bibtex can find the .bib files, but kpathsea splits that variable on commas:
# if the project path contains a comma (e.g. "(Q1, Renewable Energy)")
# the lookup fails. Running bibtex from the project root avoids this.
# Note: if a project ever used \include + bibtex, this would need revisiting,
# because bibtex would not find the secondary .aux files. None do today.
$bibtex_fudge = 0;

# --- build/ structure ---
# Recreate the project folder hierarchy inside build/
# so \include files in subfolders find their output.
sub create_build_dirs {
    my $out = $out_dir || 'build';
    system("find . -type d ! -path './$out*' ! -path './.git*' -exec mkdir -p '$out/{}' \\; 2>/dev/null");
}
create_build_dirs();

# --- Automatic cleanup ---
# $success_cmd runs ONLY when latexmk has completed every pass
# successfully (latex, bibtex/biber, makeindex...). If anything fails,
# nothing is cleaned and you can inspect the .log/.blg files.
# Keeps the PDF and synctex; deletes the remaining intermediates.
{
    my $out = $out_dir || 'build';
    $success_cmd = "find '$out' -type f ! -name '*.pdf' ! -name '*.synctex.gz' -delete 2>/dev/null; find '$out' -mindepth 1 -type d -empty -delete 2>/dev/null; true";
}
