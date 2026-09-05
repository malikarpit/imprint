.PHONY: test lint clean install

test:
	PYTHONPATH=src pytest tests/ -v

coverage:
	PYTHONPATH=src pytest tests/ --cov=src/imprint --cov-report=term-missing

install:
	pip install -e ".[dev]"

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf build/ dist/ *.egg-info .pytest_cache .coverage
