"""Fetch or verify the public Su & Bai (2020) PLOS ONE motor dataset by SHA-256."""
import argparse
import hashlib
import shutil
import urllib.request
from pathlib import Path

EXPECTED_SHA256 = "1aefa1465b667555a9341dc8eca11328a448f585dbebc3a2c4dfab0f9b207941"
PLOS_URL = "https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0238000.s002&type=supplementary"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser(description="Download or verify sources/plos-0238000-motor.csv")
    ap.add_argument("--out", type=Path, default=Path("sources/plos-0238000-motor.csv"))
    ap.add_argument("--verify-only", action="store_true")
    ap.add_argument("--from-path", type=Path, help="Copy from an already downloaded local CSV before verifying SHA-256")
    args = ap.parse_args()

    if args.from_path:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(args.from_path, args.out)
    elif not args.out.exists():
        if args.verify_only:
            raise SystemExit(f"Missing dataset at {args.out}")
        args.out.parent.mkdir(parents=True, exist_ok=True)
        print(f"Downloading Su & Bai (2020) supporting dataset to {args.out} ...")
        req = urllib.request.Request(PLOS_URL, headers={"User-Agent": "TAIMMA2027-Repro/1.0"})
        with urllib.request.urlopen(req, timeout=120) as resp, args.out.open("wb") as dst:
            shutil.copyfileobj(resp, dst)

    actual = sha256_file(args.out)
    if actual != EXPECTED_SHA256:
        raise SystemExit(f"SHA-256 mismatch: got {actual}, expected {EXPECTED_SHA256}")
    print(f"DATASET VERIFIED PASS: {args.out} (sha256={actual})")


if __name__ == "__main__":
    main()
