"""Developer bootstrap script to configure local development environment."""

import subprocess
import sys


def main() -> None:
    print("Bootstrapping IMPRINT development environment...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-e", ".[dev]"])
    print("Environment successfully initialized.")


if __name__ == "__main__":
    main()
