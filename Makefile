.PHONY: check paper

check:
	python3 verify26.py
	python3 test26.py
	lean Colouring26.lean

paper:
	pdflatex -halt-on-error -interaction=nonstopmode colouring26.tex
	pdflatex -halt-on-error -interaction=nonstopmode colouring26.tex
