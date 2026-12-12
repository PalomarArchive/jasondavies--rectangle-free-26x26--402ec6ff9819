.PHONY: check paper check-paper

check:
	python3 verify26.py
	python3 test26.py
	lean Colouring26.lean

paper:
	python3 figure26.py
	pdflatex -halt-on-error -interaction=nonstopmode colouring26.tex
	pdflatex -halt-on-error -interaction=nonstopmode colouring26.tex

check-paper:
	python3 test26.py
	python3 check_pdf.py
