"""`pfb book <hypothesis_id> [--runs-dir DIR] [--prop-mc N --prop-seed S]`: the
pfb.book/1 object of a registered schema-3 book as one JSON object on stdout (pfb.app.book_report; this module
only parses and prints). A refusal prints the refusal object and "refused: <code>: <reason>" on stderr, exit
2. Reads only: nothing is appended and N does not move."""

from __future__ import annotations

import json
from pathlib import Path

import typer

from pfb import app as service
from pfb.cli.run_cmd import refused

book_app = typer.Typer(help="A registered book (schema 3) read as one test.")

DEFAULT_RUNS_DIR = Path(__file__).resolve().parents[3] / "runs"
RUNS_DIR_OPTION = typer.Option(DEFAULT_RUNS_DIR, "--runs-dir", help="The runs directory (default runs/).")
PROP_MC_OPTION = typer.Option(
    None, "--prop-mc", help="Prop Monte Carlo paths on [book].account (with --prop-seed)."
)
PROP_SEED_OPTION = typer.Option(None, "--prop-seed", help="Seed of the prop Monte Carlo (with --prop-mc).")


@book_app.command("book")
def book_command(
    hypothesis_id: str = typer.Argument(..., help="The registered book's hypothesis id."),
    runs_dir: Path = RUNS_DIR_OPTION,
    prop_mc: int | None = PROP_MC_OPTION,
    prop_seed: int | None = PROP_SEED_OPTION,
) -> None:
    """The pooled book's report: capped and uncapped totals, gate, clause 8, rho check, caps, prop rows."""
    try:
        with service.using(runs_dir=runs_dir):
            out = service.book_report(hypothesis_id, prop_mc=prop_mc, prop_seed=prop_seed)
    except service.Refused as exc:
        raise refused(exc, True) from exc
    typer.echo(json.dumps(out, sort_keys=True, separators=(",", ":")))
