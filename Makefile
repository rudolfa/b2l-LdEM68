.PHONY: all book pilot arithmetik figures vec diff clean distclean

PDF_SRC := Lehrgang_der_Elementarmathematik_1968.pdf
BUILD_DIR := build
FIG_SENTINEL := figures/scans/bild494.png
LATEXMK_FLAGS := -lualatex -interaction=nonstopmode -halt-on-error -outdir=$(BUILD_DIR)
VEC_SRCS := $(wildcard figures/tikz/vec_*.tex)
VEC_PDFS := $(patsubst figures/tikz/vec_%.tex,figures/vec/%.pdf,$(VEC_SRCS))

all: book

$(FIG_SENTINEL): tools/figures_manifest.json tools/extract_figures.py
	python3 tools/extract_figures.py

figures:
	python3 tools/extract_figures.py

figures/vec/%.pdf: figures/tikz/vec_%.tex style/lehrgang-tikz.sty
	@mkdir -p figures/vec
	lualatex -interaction=nonstopmode -halt-on-error -output-directory=figures/vec -jobname=$* $< > /dev/null
	@rm -f figures/vec/$*.aux figures/vec/$*.log

vec: $(VEC_PDFS)

pilot: $(FIG_SENTINEL)
	mkdir -p $(BUILD_DIR)
	latexmk $(LATEXMK_FLAGS) -jobname=lehrgang_pilot -usepretex='\def\pilotmode{1}' main.tex

arithmetik: $(FIG_SENTINEL)
	mkdir -p $(BUILD_DIR)
	latexmk $(LATEXMK_FLAGS) -jobname=lehrgang_arithmetik -usepretex='\def\pilotmode{2}' main.tex

book: $(FIG_SENTINEL)
	mkdir -p $(BUILD_DIR)
	latexmk $(LATEXMK_FLAGS) -jobname=lehrgang_1968 -usepretex='\def\pilotmode{0}' main.tex

diff: book
	python3 tools/render_diff.py --gen $(BUILD_DIR)/lehrgang_1968.pdf

clean:
	latexmk -C -outdir=$(BUILD_DIR) -jobname=lehrgang_pilot main.tex || true
	latexmk -C -outdir=$(BUILD_DIR) -jobname=lehrgang_arithmetik main.tex || true
	latexmk -C -outdir=$(BUILD_DIR) -jobname=lehrgang_1968 main.tex || true

distclean: clean
	rm -rf $(BUILD_DIR)
