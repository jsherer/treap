.PHONY: test clean install help

# Python interpreter
PYTHON := env/bin/python

help:
	@echo "Available targets:"
	@echo "  install  - Install dependencies"
	@echo "  test     - Run all tests"
	@echo "  clean    - Remove generated files"
	@echo "  help     - Show this message"

install:
	python3 -m venv env
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install pytest

test:
	$(PYTHON) -m pytest test_treap.py -v

clean:
	rm -rf __pycache__
	rm -rf .pytest_cache
	rm -rf *.pyc
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true