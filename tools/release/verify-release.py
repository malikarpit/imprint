"""Verify release packages and checksums."""

import hashlib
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
    checksums_path = dist_dir / "SHA256SUMS"

    if not checksums_path.exists():
        print(f"Error: {checksums_path} does not exist. Run package.py first.", file=sys.stderr)
        sys.exit(1)

    print("Verifying release distribution checksums...")
    all_ok = True
    with open(checksums_path, "r", encoding="utf-8") as sum_file:
        for line in sum_file:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split(maxsplit=1)
            if len(parts) != 2:
                continue
            expected_hash, filename = parts
            file_path = dist_dir / filename.strip()
            if not file_path.exists():
                print(f"  [MISSING] {filename}")
                all_ok = False
                continue
            actual_hash = sha256_file(file_path)
            if actual_hash.lower() == expected_hash.lower():
                print(f"  [OK] {filename} matches expected SHA-256")
            else:
                print(f"  [FAIL] {filename} hash mismatch! Expected {expected_hash}, got {actual_hash}")
                all_ok = False

    if not all_ok:
        print("\nVerification FAILED.", file=sys.stderr)
        sys.exit(1)

    print("\nAll release artifacts successfully verified.")


if __name__ == "__main__":
    main()
