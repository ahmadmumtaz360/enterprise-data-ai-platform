"""Reject agent changes outside allowed paths, symlinks and non-engineering patches."""

import subprocess
import sys
from pathlib import PurePosixPath

ALLOWED = {
    "src",
    "tests",
    "docs",
    "dbt",
    "spark",
    "ml",
    "data",
    "dashboard",
    "observability",
    "helm",
    "infra",
}
ENGINEERING = ALLOWED - {"docs"}


def validate(patch):
    result = subprocess.run(
        ["git", "apply", "--numstat", "-z", patch], check=True, capture_output=True, text=True
    )
    paths = [entry.split("\t", 2)[2] for entry in result.stdout.split("\0") if entry]
    if not paths or not any(PurePosixPath(p).parts[0] in ENGINEERING for p in paths):
        raise ValueError("Patch must contain an engineering change")
    for path in paths:
        parts = PurePosixPath(path).parts
        if (
            not parts
            or parts[0] not in ALLOWED
            or ".." in parts
            or "\\" in path
            or path.startswith("/")
        ):
            raise ValueError("Patch contains a forbidden path")
        if any(p.startswith(".") for p in parts) or any(
            path.endswith(s) for s in (".tfstate", ".tfvars", ".pem", ".key")
        ):
            raise ValueError("Patch contains a sensitive path")
    summary = subprocess.run(
        ["git", "apply", "--summary", patch], check=True, capture_output=True, text=True
    ).stdout
    if "120000" in summary or "160000" in summary:
        raise ValueError("Symlinks and submodules are prohibited")
    return paths


if __name__ == "__main__":
    validate(sys.argv[1])
