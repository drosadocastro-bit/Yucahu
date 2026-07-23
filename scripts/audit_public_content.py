"""Fail when a publication candidate contains restricted material."""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
import unicodedata
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MAX_FILE_BYTES = 500_000
BLOCKED_SUFFIXES = {
    ".7z", ".csv", ".dll", ".dylib", ".jsonl", ".pdf", ".so", ".tar", ".tsv", ".zip"
}
BLOCKED_PARTS = {"data", "dataset", "datasets", "decks", "engine", "reference", "sdk", "submissions"}
BLOCKED_TOKEN_HASHES = {
    "190366c01400c5ef0d63dece9dadac611c1ac804925d8b81cfdbe249256bdd46",
    "1aa93c6bdf90127eac7074ee73470f9bc0b8817b7850361d1a7d36a33a2586c2",
    "2691c3debca036520490784f59d74be52e06daa2f30adb58ec3b2e7fd3a82c22",
    "3228a6202a1a4238c86bf429aa6c4791731a3b806fc9862f76e2b7eb38218eaf",
    "61c220d696ce5502ac914eb31e855cc2dd2b6b5ff5dc7a95c5a0fdcc924cb076",
    "7a119b0b733c0b3305e37cebca90d99de29913c88ef1e34fa2bf880f83c6bcb9",
    "95a5a28504a8bc51948c6aeb5047675c149f4a4136bbf47001da208844e2c251",
    "971ff4fe05f1490588793b802ee3a1ff6c1241ee7ffd1e636c4b558b9f287fcc",
    "b4f4acb4305678dd21df5a68cfb9a75c677f8c71fe1d3bdc859a63da3a3d6fdc",
    "c0a4942143e872cd1ae29fc759e04526de2e909ac1732734d38550a29c2e2516",
    "d782fbdb1c4cc093df74c833b8ac7baeba7c01369c7309c21ae0bb6947d73ca2",
    "e20f259844ccf2fe0f5b43d65f0a0cc41dd5fe1f874992cc3f0743f2699e4b09",
    "eaa2bded32cc585d3f37c5319abe8890ad28a697ed66d5823f10536cc9c0fdb9",
}
WORD_PATTERN = re.compile(r"[^\W_]+(?:\s+[^\W_]+)?", re.UNICODE)


def tracked_files() -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=ROOT,
        check=True,
        capture_output=True,
    )
    return [ROOT / value.decode("utf-8") for value in result.stdout.split(b"\0") if value]


def normalized_hash(value: str) -> str:
    normalized = unicodedata.normalize("NFKC", value).casefold()
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def audit(paths: list[Path]) -> list[str]:
    findings: list[str] = []
    for path in paths:
        relative = path.relative_to(ROOT)
        lowered_parts = {part.casefold() for part in relative.parts}
        if lowered_parts & BLOCKED_PARTS:
            findings.append(f"blocked path: {relative}")
        if path.suffix.casefold() in BLOCKED_SUFFIXES or path.name.casefold().endswith(".tar.gz"):
            findings.append(f"blocked file type: {relative}")
        if path.stat().st_size > MAX_FILE_BYTES:
            findings.append(f"file exceeds {MAX_FILE_BYTES} bytes: {relative}")
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            findings.append(f"non-text tracked file: {relative}")
            continue
        for token in WORD_PATTERN.findall(text):
            if normalized_hash(token) in BLOCKED_TOKEN_HASHES:
                findings.append(f"blocked protected-name token in: {relative}")
                break
    return findings


def main() -> int:
    findings = audit(tracked_files())
    if findings:
        print("Publication audit failed:")
        for finding in sorted(set(findings)):
            print(f"- {finding}")
        return 1
    print("Publication audit passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
