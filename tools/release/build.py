"""Release build automation script."""

import subprocess
import sys


def main() -> None:
    print("Building IMPRINT distribution packages...")
    try:
        import build  # noqa: F401
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "build"])
    subprocess.check_call([sys.executable, "-m", "build"])
    print("Build complete. Artifacts in dist/")


if __name__ == "__main__":
    main()
