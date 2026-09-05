"""Generate synthetic multi-language project samples for test verification."""

import argparse
from pathlib import Path


SAMPLE_FILES = {
    "src/main.py": '# IMPRINT-identity: IMPRINT-M1-SYNTHETIC\n# IMPRINT-project: IMPRINT-P-SYNTHETIC\n"""Main module."""\n\ndef run():\n    return "Hello from IMPRINT"\n',
    "src/utils.js": '// IMPRINT-identity: IMPRINT-M1-SYNTHETIC\n/** Utility module. */\nexport function calculate(x) {\n  return x * 2;\n}\n',
    "src/types.ts": '// IMPRINT-identity: IMPRINT-M1-SYNTHETIC\nexport interface UserProfile {\n  id: string;\n  name: string;\n}\n',
    "src/core.c": '/* Core implementation */\n// IMPRINT-identity: IMPRINT-M1-SYNTHETIC\n#include <stdio.h>\nint get_version(void) {\n    return 1;\n}\n',
    "src/logic.cpp": '// C++ Logic\n// IMPRINT-identity: IMPRINT-M1-SYNTHETIC\n#include <iostream>\nnamespace Imprint {\n    int compute() { return 42; }\n}\n',
    "web/index.html": '<!DOCTYPE html>\n<!-- IMPRINT-identity: IMPRINT-M1-SYNTHETIC -->\n<html>\n<head><title>Test Project</title></head>\n<body>\n  <h1>IMPRINT Test</h1>\n</body>\n</html>\n',
    "web/style.css": '/* App styling */\n/* IMPRINT-identity: IMPRINT-M1-SYNTHETIC */\nbody {\n  margin: 0;\n  padding: 1rem;\n  font-family: sans-serif;\n}\n',
    "db/schema.sql": '-- Database schema\n-- IMPRINT-identity: IMPRINT-M1-SYNTHETIC\nCREATE TABLE IF NOT EXISTS audit_log (\n  id SERIAL PRIMARY KEY,\n  action VARCHAR(64) NOT NULL\n);\n',
}


def generate(target_dir: Path) -> None:
    target_dir.mkdir(parents=True, exist_ok=True)
    for rel_path, content in SAMPLE_FILES.items():
        file_path = target_dir / rel_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")
        print(f"  Created: {rel_path}")
    print(f"\nSynthetic project generated in: {target_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic multi-language sample project.")
    parser.add_argument("--target", "-t", type=Path, default=Path("sample_project"), help="Target directory")
    args = parser.parse_args()
    generate(args.target)


if __name__ == "__main__":
    main()
