# ============================================================
#  latexmk - configuración GLOBAL
# ============================================================
# Aquí van SOLO los valores comunes a todos los proyectos.
# Cada proyecto puede sobrescribirlos en su propio .latexmkrc:
# latexmk lee ~/.latexmkrc primero y <proyecto>/.latexmkrc después.

$pdf_mode = 1;
$out_dir  = 'build';

# Motor por defecto: xelatex.
$pdflatex = 'xelatex -synctex=1 -interaction=nonstopmode -file-line-error %O %S';

$force_mode = 1;

# --- Bibliografía ---
# NO se fija $bibtex a propósito: así latexmk elige solo:
#   - biber  si el documento genera <base>.bcf (biblatex)
#   - bibtex si no (natbib / \bibliography clásico)
# Solo damos prioridad al biber local si existe, porque el de
# TeX Live 2025 está roto en macOS 27 (cambio de sintaxis de lipo).
if (-x "$ENV{HOME}/.local/bin/biber") {
    $biber = "$ENV{HOME}/.local/bin/biber %O %S";
}

# No cambiar de directorio a build/ al ejecutar bibtex.
# Con -outdir, latexmk añade la carpeta del proyecto a BIBINPUTS para que
# bibtex encuentre los .bib, pero kpathsea parte esa variable por comas:
# si la ruta del proyecto contiene una coma (p. ej. "(Q1, Renewable Energy)")
# la búsqueda falla. Ejecutando bibtex desde la raíz del proyecto se evita.
# Nota: si algún proyecto usara \include + bibtex, habría que revisar esto,
# porque bibtex no encontraría los .aux secundarios. Ninguno lo usa hoy.
$bibtex_fudge = 0;

# --- Estructura de build/ ---
# Crea en build/ la misma jerarquía de carpetas que en el proyecto,
# para que los \include de subcarpetas encuentren su salida.
sub create_build_dirs {
    my $out = $out_dir || 'build';
    system("find . -type d ! -path './$out*' ! -path './.git*' -exec mkdir -p '$out/{}' \\; 2>/dev/null");
}
create_build_dirs();

# --- Limpieza automática ---
# $success_cmd se ejecuta SOLO cuando latexmk ha terminado correctamente
# TODAS las pasadas (latex, bibtex/biber, makeindex...). Si algo falla,
# no se limpia nada y puedes inspeccionar los .log/.blg.
# Conserva el PDF y el synctex; borra el resto de intermedios.
{
    my $out = $out_dir || 'build';
    $success_cmd = "find '$out' -type f ! -name '*.pdf' ! -name '*.synctex.gz' -delete 2>/dev/null; find '$out' -mindepth 1 -type d -empty -delete 2>/dev/null; true";
}
