# Übersetzungshinweise

Das Buch "Lehrgang der Elementarmathematik von 1968" stammt von der Webseite https://mathematikalpha.de/

Ich habe es lediglich für den persöhnlichen Gebrauch transformiert.

Das Buch wird mit dem Befehl

```bash
make book
```

übersetzt.

Wenn einzelne Grafiken angepasst wurden können diese mittels

```bash
make figures/vec/bild<no>.pdf
```

übersetzt werden.

## Voraussetzungen

Um das Projekt (z. B. mit make book, make vec oder make diff) zu bauen, werden folgende Softwarekomponenten benötigt:

1. Build-Werkzeuge
    - GNU Make – für die Build-Targets im Makefile
    - latexmk – steuert die mehrfachen LaTeX- und Index-Läufe gemäß latexmkrc

2. TeX-Distribution (z. B. TeX Live)
    - TeX-Engine: lualatex (erforderlich für UTF-8, fontspec und unicode-math)
    - Index-Generator: upmendex (in latexmkrc:9 für das Sachwortverzeichnis mit style/lehrgang.ist konfiguriert)
    - Schriften (OpenType):
        - TeX Gyre Schola
        - TeX Gyre Schola Math
    - LaTeX-Klassen & -Pakete (verwendet in main.tex, style/lehrgang.sty, style/lehrgang-tikz.sty und figures/tikz/):
        - Klassen: scrbook (KOMA-Script), standalone (für einzelne TikZ-Vektorgrafiken)
        - Sprache & Typografie: babel (mit deutscher Unterstützung babel-german), fontspec, unicode-math, icomma, microtype,
        scrlayer-scrpage
        - Mathematik: amsmath, mathtools, empheq, cancel
        - Layout, Tabellen, Listen & Index: geometry, xcolor, graphicx, wrapfig, array, booktabs, tabularx, multirow, multicol,
        enumitem, tasks, needspace, tcolorbox, imakeidx, hyperref
        - Grafik: tikz (PGF) sowie pgfplots (Kompatibilität 1.18)

3. Python & PDF-Werkzeuge (für Bildextraktion und Diff-Tools)

    Wird automatisch beim ersten Build (falls figures/scans/bild494.png fehlt) sowie für make figures, make diff und tools/compare_tikz.py benötigt:

    - Python 3 (Standardbibliothek + from __future__ import annotations)
    - Pillow (PIL) – Python-Bildverarbeitungsbibliothek (genutzt in tools/extract_figures.py, tools/render_diff.py und
    tools/compare_tikz.py)
    - Poppler-Utils (pdftoppm) – zum Rendern der PDF-Seiten in PNGs bei 300 DPI bzw. für die Vergleichsbilder

  (Hinweis: Unter Linux decken typischerweise Pakete wie texlive-full – oder gezielt texlive-luatex, texlive-lang-german, texlive-
  fonts-recommended/tex-gyre, texlive-latex-extra, texlive-pictures, texlive-science, latexmk – zusammen mit make, poppler-utils,
  python3 und python3-pil alle Voraussetzungen ab.)

