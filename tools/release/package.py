"""Package release assets and generate checksums."""

import hashlib
import os
import subprocess
import sys
from pathlib import Path


def sha256_file(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent.parent
    dist_dir = repo_root / "dist"

    print("Step 1: Building distribution artifacts...")
    if dist_dir.exists():
        for f in dist_dir.iterdir():
            if f.is_file():
                f.unlink()

    try:
        import build
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "build"])
    subprocess.check_call([sys.executable, "-m", "build", str(repo_root)])

    print("Step 2: Generating SHA-256 checksums...")
    checksums_path = dist_dir / "SHA256SUMS"
    with open(checksums_path, "w", encoding="utf-8") as sum_file:
        for item in sorted(dist_dir.glob("*")):
            if item.name == "SHA256SUMS" or not item.is_file():
                continue
            digest = sha256_file(item)
            line = f"{digest}  {item.name}\n"
            sum_file.write(line)
            print(f"  {item.name}: {digest}")

    print(f"\nPackaging complete. Checksums written to: {checksums_path}")


if __name__ == "__main__":
    main()
