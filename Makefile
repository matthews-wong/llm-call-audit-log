.PHONY: validate test demo

validate: test demo

test:
	python3 -m unittest discover -s tests

# Exits non-zero unless the intact log verifies and the tampered one is caught.
demo:
	PYTHONPATH=. python3 scripts/demo.py
