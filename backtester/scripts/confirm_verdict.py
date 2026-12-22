"""The verdict of a registered confirmation read (rule R4): the ONLY source of that verdict.

A thin wrapper over pfb.confirm: compute_verdict (pins, ledger, hash-checked run folders), then the registry's
append_confirm_verdict and a registry checkpoint. Prints one JSON object; exit 0 on a verdict (or a dry run),
2 on a refusal (nothing written). This file's sha256 is pinned in the read's record: any edit refuses the
verdict (ScriptHashMismatch). The form comes from the record: there is no flag to choose it.
    PYTHONDONTWRITEBYTECODE=1 uv run --no-sync python scripts/confirm_verdict.py --read J
        [--close-open] [--dry-run] [--runs-dir DIR]
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from pfb.confirm.errors import ConfirmError
from pfb.confirm.verdict_errors import VerdictRefused
from pfb.confirm.verdict_io import compute_verdict
from pfb.data.paths import DEFAULT_PATHS_TOML, load_paths
from pfb.registry.api import RegistryConfig, checkpoint
from pfb.registry.errors import LedgerNotTracked, RegistryError

REPO = Path(__file__).resolve().parents[1]
DEFAULT_RUNS_DIR = REPO / "runs"
EXIT_OK, EXIT_REFUSED = 0, 2


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Verdict of confirmation read J (writes one ledger line).")
    parser.add_argument("--read", type=int, required=True, help="the read's index j")
    parser.add_argument("--close-open", action="store_true", help="close an open member run as FAIL run_open")
    parser.add_argument("--dry-run", action="store_true", help="compute and print; write nothing")
    parser.add_argument("--runs-dir", type=Path, default=DEFAULT_RUNS_DIR, help="run folders (default runs/)")
    return parser


def run(args: argparse.Namespace, config: RegistryConfig) -> dict[str, Any]:
    from pfb.registry.confirmreg import append_confirm_verdict

    body = compute_verdict(config, args.read, runs_dir=args.runs_dir, close_open=args.close_open)
    if args.dry_run:
        return {"status": "dry_run", "verdict": body}
    line = append_confirm_verdict(config, body)
    try:
        done = checkpoint(config)
        commit = None if done is None else done.commit
        saved: dict[str, Any] = {"commit": commit}
    except LedgerNotTracked as exc:
        saved = {"commit": None, "skipped": f"LedgerNotTracked: {exc}"}
    return {"status": "ok", "verdict": body, "line_sha256": line.sha256, "checkpoint": saved}


def main(argv: Sequence[str] | None = None, *, config: RegistryConfig | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        cfg = config or RegistryConfig.for_repo(load_paths(DEFAULT_PATHS_TOML).upstream_root)
        out = run(args, cfg)
    except (VerdictRefused, ConfirmError) as exc:
        out, code = {"status": "refused", "error": {"code": exc.code, "reason": exc.reason}}, EXIT_REFUSED
    except RegistryError as exc:
        out, code = (
            {"status": "refused", "error": {"code": type(exc).__name__, "reason": str(exc)}},
            EXIT_REFUSED,
        )
    else:
        code = EXIT_OK
    print(json.dumps(out, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
