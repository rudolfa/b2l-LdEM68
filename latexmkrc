# Latexmk-Konfiguration für „Lehrgang der Elementarmathematik“ (1968)
# Verwendet LuaLaTeX wegen TeX Gyre Schola + unicode-math + UTF-8.

$pdf_mode = 4; # 4 = lualatex
$lualatex = 'lualatex -interaction=nonstopmode -halt-on-error -synctex=1 %O %S';
set_tex_cmds( '-interaction=nonstopmode -halt-on-error -synctex=1 %O %S' );
$out_dir = 'build';
$bibtex_use = 0;
$makeindex = 'upmendex -s style/lehrgang.ist %O -o %D %S';

# Sauberes Aufräumen bei latexmk -c
$clean_ext .= ' synctex.gz idx ind ilg run.xml nav snm';
