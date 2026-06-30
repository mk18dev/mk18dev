.PHONY: install test signal

install:
	python -m pip install -e .

test:
	python -m pytest -q

signal:
	python -m profile_cards signal --out out
