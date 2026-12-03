#!/usr/bin/env python
"""Validate a submission bundle directory with the organisers' own checks, then
optionally write submission.zip.

Usage:
    .venv/bin/python notebooks/02-agent-config/validate_bundle.py <bundle_dir> [--zip <out.zip>]

Runs adk_submission.validate_directory and discover_declared_models exactly as
scripts/inference.py does on the scorer, prints the declared model, the files
that will be packaged, and their sha256, and refuses to zip if anything fails.
Only files with allowed extensions are packaged; README.md in the bundle is
skipped because the scorer would otherwise treat it as a prompt file.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import zipfile
from pathlib import Path

ALLOWED = {".yaml", ".yml", ".md", ".txt", ".py", ".json", ".safetensors"}
ALLOWED_MODELS = {
    "gemma-4-31b-it-qat-w4a16-ct",
    "gemma-4-12b-it-qat-w4a16-ct",
    "gemma-4-e4b-it-qat-w4a16-ct",
    "gemma-4-e2b-it-qat-w4a16-ct",
}
SKIP_NAMES = {"README.md"}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("bundle_dir")
    ap.add_argument("--zip", dest="zip_path", default=None)
    args = ap.parse_args()
    root = Path(args.bundle_dir).resolve()
    if not root.is_dir():
        print(f"not a directory: {root}")
        return 2

    from adk_submission import validate_directory, discover_adapters  # noqa: E402
    from adk_submission.discovery import discover_declared_models  # noqa: E402
    from swegemma.config import ALLOWED_ADAPTER_EXTENSIONS, build_submission_limits  # noqa: E402

    limits, _ = build_submission_limits()
    try:
        models = discover_declared_models(root)
        validate_directory(root, limits=limits)
    except Exception as exc:  # the validator raises typed errors with clear messages
        print(f"FAIL  {type(exc).__name__}: {exc}")
        return 1

    if len(models) != 1 or next(iter(models)) not in ALLOWED_MODELS:
        print(f"FAIL  declared models must be exactly one allowed alias, got {sorted(models)}")
        return 1
    adapters = getattr(discover_adapters(str(root), adapter_extensions=ALLOWED_ADAPTER_EXTENSIONS), "adapters", {}) or {}

    files = sorted(
        p for p in root.rglob("*")
        if p.is_file() and p.suffix.lower() in ALLOWED and p.name not in SKIP_NAMES and not p.name.startswith(".")
    )
    total = sum(p.stat().st_size for p in files)
    print(f"OK    model={next(iter(models))}  adapters={sorted(adapters) or 'none'}  files={len(files)}  bytes={total:,}")
    for p in files:
        digest = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
        print(f"      {digest}  {p.relative_to(root)}")

    if args.zip_path:
        out = Path(args.zip_path).resolve()
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
            for p in files:
                zf.write(p, p.relative_to(root).as_posix())
        with zipfile.ZipFile(out) as zf:
            names = zf.namelist()
            assert zf.testzip() is None
            assert "agent.yaml" in names or "agent.yml" in names or "root_agent.yaml" in names or "root_agent.yml" in names
        print(f"ZIP   {out}  ({out.stat().st_size:,} bytes, {len(names)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
