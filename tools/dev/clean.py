"""Clean build artifacts, cache directories, and test caches."""

import shutil
from pathlib import Path


def main() -> None:
    root = Path(__file__).parent.parent.parent
    patterns = [
        "__pycache__",
        "*.pyc",
        ".pytest_cache",
        ".coverage",
        "htmlcov",
        "dist",
        "build",
        "*.egg-info",
    ]
    for p in patterns:
        for match in root.glob(f"**/{p}"):
            if ".venv" in match.parts:
                continue
            if match.is_dir():
                shutil.rmtree(match, ignore_errors=True)
            elif match.is_file():
                match.unlink(missing_ok=True)
    print("Cleaned all temporary build and cache artifacts.")


if __name__ == "__main__":
    main()
