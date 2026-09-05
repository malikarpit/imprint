# Contributing to IMPRINT

Thank you for your interest in contributing to IMPRINT!

---

## 🛠 Development Setup

1. Ensure Python 3.11+ is installed.
2. Clone the repository and install in editable mode:
   ```bash
   pip install -e ".[dev]"
   ```
3. Run test suite:
   ```bash
   pytest tests/ -v
   ```

---

## 📐 Code Guidelines
- Follow PEP 8 and use type hints throughout.
- Keep security-critical code deterministic and side-effect free.
- Ensure all new features have accompanying unit tests and maintain >90% test coverage.
