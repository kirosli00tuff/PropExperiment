"""Scratch world for the app's end-to-end pass: SYNTHETIC data only.

Builds, under a scratch directory, what tests/api/api_env.py builds (a temporary repository copy, ledger,
runs directory, one synthetic run, a fictional closed-window table and catalog, a private machine
lock), then serves the built app (app/web/dist) and the real pfb.api on 127.0.0.1 with a random token.
Never the real ledger, runs/ or a bar store. Prints `WORLD_URL <url>` (the token is in the fragment; never
write it into a file) once the server is bound. Stops on SIGTERM or SIGINT.

    uv run --no-sync python app/web/e2e/scratch_world.py <scratch-dir>
"""

from __future__ import annotations

import secrets
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tests" / "api"))
sys.path.insert(0, str(REPO / "tests" / "registry"))

from api_env import build_env  # noqa: E402  # pyright: ignore[reportMissingImports]

from pfb.api.serve import serve  # noqa: E402
from pfb.api.server import DIST_DIR  # noqa: E402


def add_prop_outputs(api) -> None:  # type: ignore[no-untyped-def]
    """`pfb prop` of the synthetic run on three plans and on every plan (hidden flags point it at the scratch
    runs directory and ledger; the plan files are the repository's public rule configs, read only), so the
    Prop cockpit and the prop detail have live data. A failure is printed, not fatal."""
    from pfb.dash import actions

    base = api.env.repo
    where = ["--runs-dir", str(base / "runs"), "--ledger", str(base / "ledger" / "registry.jsonl"),
             "--firms-dir", str(REPO / "config" / "firms")]  # fmt: skip
    calls = [["matrix", api.run_id]]
    for firm, plan, size in (
        ("bulenox", "qualification_option1", "50k"),
        ("lucid", "lucidflex", "50k"),
        ("topstep", "combine_xfa_standard", "50k"),
    ):
        calls.append([api.run_id, "--firm", firm, "--plan", plan, "--size", size])
    for args in calls:
        done = actions.run_cli(
            ["prop", *args, "--mc", "2000", "--seed", "7", "--json", *where],
            config=api.config,
            lock_path=api.lock,
            timeout_s=600,
        )
        if done.returncode != 0:
            print(
                f"prop {args[:1]} failed: {(done.stderr or done.stdout or '')[-200:]}",
                file=sys.stderr,
                flush=True,
            )


def main(argv: list[str]) -> int:
    base = Path(argv[1]).resolve()
    scratch_root = Path.home() / ".cache" / "pfb"
    if scratch_root not in base.parents:
        print(f"refusing: the scratch dir must be under {scratch_root}", file=sys.stderr)
        return 2
    base.mkdir(parents=True, exist_ok=True)
    api = build_env(base)
    # The plan files (public rule configs, no market data) the Run panel lists; the scratch repository has
    # none.
    shutil.copytree(REPO / "config" / "firms", api.env.repo / "config" / "firms", dirs_exist_ok=True)
    add_prop_outputs(api)
    api.env.commit()
    token = secrets.token_hex(32)

    import pfb.api.server as server_module

    original = server_module.create_app

    def patched(config, tok, **kwargs):  # type: ignore[no-untyped-def]
        kwargs.update(sources=api.sources, lock_path=api.lock)
        return original(config, tok, **kwargs)

    import pfb.api.serve as serve_module
    from pfb.dash import actions
    from pfb.dash.view_run import NOT_COMMITTED_CODE

    def scratch_dry_run(hyp_path, **_kwargs):  # type: ignore[no-untyped-def]
        """The real dry run is a child `pfb hypothesis register --dry-run` that resolves the strategy against
        the REAL repository, so it cannot see this scratch repository. Stand in for it: refused as not
        committed until the hypothesis file is in the scratch git index, then ok. Nothing is registered either
        way."""
        import subprocess

        tracked = (
            subprocess.run(
                ["git", "-C", str(api.env.repo), "ls-files", "--error-unmatch", str(hyp_path)],
                capture_output=True,
            ).returncode
            == 0
        )
        if tracked:
            return actions.DryRun(True, (), "would register (scratch stand-in)")
        return actions.DryRun(
            False,
            (actions.Refusal(NOT_COMMITTED_CODE, "the hypothesis file is not committed yet"),),
            "1 refusal(s)",
        )

    actions.dry_run = scratch_dry_run

    serve_module.create_app = patched  # the fictional sources; nothing else changes

    def ready(port: int) -> None:
        print(f"WORLD_URL http://127.0.0.1:{port}/#token={token}", flush=True)
        print(f"WORLD_RUN {api.run_id}", flush=True)

    serve(api.config, token, port=0, dist_dir=DIST_DIR, on_ready=ready)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
