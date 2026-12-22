"""Helpers of the API tests (fixtures in conftest.py): a temporary repository, ledger and runs
directory, one synthetic run made by the
real `pfb run --kind synthetic --json` child (pfb.dash.actions.run_cli), a fictional closed-window table and
catalog and a temporary machine lock. Nothing touches this repository's ledger or runs/, and
no real bar store is opened (the bar reader of a real-data run is a fake here)."""

from __future__ import annotations

import hashlib
import json
import sys
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "registry"))

from registry_env import Env  # noqa: E402  # pyright: ignore[reportMissingImports]

from pfb.dash import actions  # noqa: E402
from pfb.dash.data import DashConfig  # noqa: E402
from pfb.dash.windows import Sources  # noqa: E402
from pfb.data.catalog import CATALOG_SCHEMA  # noqa: E402
from pfb.registry.api import create_genesis, read_state  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
TEMPLATE_TEXT = (REPO / "strategies" / "_template.py").read_text()
PORT = 48123
BASE_URL = f"http://127.0.0.1:{PORT}"
TOKEN = "example" * 6  # a test placeholder, not a real token
WRONG_TOKEN = "xxx" * 14
ROOT = "MNQ"
RUN_TIMEOUT_S = 600.0

# A fictional table and catalog (dates chosen far from any real window): MNQ is catalogued 2011-01-03 ..
# 2013-12-31 with one closed window 2012-01-02 .. 2012-03-30 inside it.
FICTION_TABLE = """
schema = "pfb.closed_windows/1"

[[window]]
id = "fiction_closed"
products = ["MNQ"]
first_trade_date = "2012-01-02"
last_trade_date = "2012-03-30"
utc_start = "2012-01-01T21:00:00Z"
utc_end = "2012-03-30T22:00:00Z"
kind = "closed by decision"
"""
CATALOG_FIRST, CATALOG_LAST = "2011-01-03", "2013-12-31"
CLOSED_INSIDE = (date(2012, 2, 1), date(2012, 2, 10))
OPEN_INSIDE = (date(2012, 4, 2), date(2012, 4, 30))
MISSING_RANGE_LAST = date(2011, 1, 2)  # the missing row runs from REFERENCE_FIRST to the day before the file


@dataclass(frozen=True)
class ApiEnv:
    config: DashConfig
    env: Any
    sha256: str
    upload_rel: str
    run_id: str
    cli_json: dict[str, Any]
    sources: Sources
    lock: Path


def fiction_sources(base: Path) -> Sources:
    toml = base / "closed_windows.toml"
    toml.write_text(FICTION_TABLE)
    entry = {
        "root": ROOT,
        "era": "research",
        "plan": None,
        "path": f"/stores/research/{ROOT}/fiction.parquet",
        "size": 1,
        "sha256": "a" * 64,
        "num_rows": 1,
        "first_trade_date": CATALOG_FIRST,
        "last_trade_date": CATALOG_LAST,
        "schema": [{"name": "trade_date", "dtype": "date32[day]"}],
        "pe_pin": None,
        "pe_pin_status": "none",
    }
    catalog = base / "catalog.json"
    body = {"schema": CATALOG_SCHEMA, "created_utc": "x", "closed_windows_sha256": "x", "files": [entry]}
    catalog.write_text(json.dumps({**body, "ignored": []}))
    return Sources(toml, hashlib.sha256(toml.read_bytes()).hexdigest(), catalog)


def build_env(base: Path) -> ApiEnv:
    env = Env(base)
    create_genesis(env.config)
    config = DashConfig(
        repo_root=env.repo, ledger_path=env.config.registry_path, runs_dir=env.repo / "runs", pe_root=env.pe
    )
    lock = base / "lock" / "run.lock"
    upload = actions.save_upload(TEMPLATE_TEXT, env.repo)
    done = actions.run_cli(
        ["run", str(env.repo / upload.rel_path), "--kind", "synthetic", "--json"],
        config=config,
        lock_path=lock,
        timeout_s=RUN_TIMEOUT_S,
    )
    assert done.returncode == 0 and done.json is not None, done.stderr
    return ApiEnv(
        config,
        env,
        upload.sha256,
        upload.rel_path,
        str(done.json["run_id"]),
        done.json,
        fiction_sources(base),
        lock,
    )


def make_client(api: ApiEnv, **options: Any) -> Any:
    from fastapi.testclient import TestClient

    from pfb.api import create_app

    settings: dict[str, Any] = {
        "port": PORT,
        "sources": api.sources,
        "lock_path": api.lock,
        # the scratch ledger stands in for "the ledger registration appends to", so no test reads
        # this repository's ledger
        "run_n_fn": lambda: read_state(api.env.config).n,
        **options,
    }
    app = create_app(api.config, TOKEN, **settings)
    return TestClient(app, base_url=BASE_URL, headers={"Authorization": f"Bearer {TOKEN}"})
