# Example: Python Project

A minimal Python project for testing the end-to-end IMPRINT workflow.

## Quick Walkthrough

```bash
cd examples/python-project
imprint init --name "ExamplePythonApp"
imprint scan
imprint sign
imprint verify
```

To test tamper detection, modify a single character in `src/calculator.py` and re-run:

```bash
imprint verify
```
