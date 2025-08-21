.PHONY: test benchmark clean install help

# Python interpreter
PYTHON := env/bin/python

help:
	@echo "Available targets:"
	@echo "  install        - Install dependencies"
	@echo "  test           - Run all tests"
	@echo "  test-pythonic  - Run Pythonic API tests only"
	@echo "  test-go        - Run Go-style API tests only"
	@echo "  benchmark      - Run performance benchmarks"
	@echo "  benchmark-small - Run benchmarks with small datasets"
	@echo "  benchmark-large - Run benchmarks with large datasets"
	@echo "  clean          - Remove generated files"
	@echo "  help           - Show this message"

install:
	python3 -m venv env
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install pytest

test:
	$(PYTHON) -m pytest treap/__tests__/ -v

test-pythonic:
	$(PYTHON) -m pytest treap/__tests__/test_pytreap.py -v

test-go:
	$(PYTHON) -m pytest treap/__tests__/test_treap.py -v

benchmark:
	cd tools && ../$(PYTHON) benchmark.py

benchmark-small:
	cd tools && ../$(PYTHON) benchmark.py 100 500 1000

benchmark-large:
	cd tools && ../$(PYTHON) benchmark.py 10000 50000 100000

clean:
	rm -rf __pycache__
	rm -rf .pytest_cache
	rm -rf *.pyc
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true