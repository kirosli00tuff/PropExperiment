"""The read-only endpoints on a synthetic run made by the real CLI child. GET
/runs/{id} carries the same numbers as `pfb run --kind synthetic --json` printed; the list, registry, equity,
trades, suite, prop, export, analysis, windows and strategy upload answer as the contract says."""

from __future__ import annotations

import json
import math
from typing import Any

from api_env import REPO, ROOT, TEMPLATE_TEXT, ApiEnv  # pyright: ignore[reportMissingImports]

from pfb.dash import actions
from pfb.registry.api import read_state

RESULT_KEYS = tuple(
    json.loads((REPO / "docs" / "result.schema.json").read_text())["$defs"]["result"]["required"]
)


def _same(a: Any, b: Any) -> bool:
    if isinstance(a, float) and math.isnan(a):
        return b is None
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_same(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_same(x, y) for x, y in zip(a, b, strict=True))
    return a == b


def test_run_detail_equals_the_cli_result_for_every_contract_key(client: Any, api_env: ApiEnv) -> None:
    # Act
    response = client.get(f"/api/v1/runs/{api_env.run_id}")
    # Assert
    assert response.status_code == 200
    body = response.json()
    differing = [k for k in RESULT_KEYS if not _same(api_env.cli_json[k], body[k])]
    assert differing == []
    assert body["kind"] == "synthetic" and body["n_added"] == 0
    assert body["saved"] is True
    assert body["begin"]["kind"] == "synthetic"
    assert body["costs"] is not None


def test_runs_list_names_the_run_with_its_n(client: Any, api_env: ApiEnv) -> None:
    # Act
    rows = client.get("/api/v1/runs").json()["rows"]
    filtered = client.get("/api/v1/runs", params={"kind": "trial"}).json()
    # Assert
    mine = [r for r in rows if r["run_id"] == api_env.run_id]
    assert len(mine) == 1
    assert mine[0]["kind"] == "synthetic" and mine[0]["net_cents"] == api_env.cli_json["net_cents"]
    assert mine[0]["n_at_run"] == api_env.cli_json["n"]
    assert filtered == {"rows": [], "total": 0}


def test_registry_is_the_ledgers_n_with_the_header_fields(client: Any, api_env: ApiEnv) -> None:
    # Act
    body = client.get("/api/v1/registry").json()
    # Assert
    assert body["schema"] == "pfb.trial_count/1"
    assert body["n"] == read_state(api_env.env.config).n
    assert set(body["dsr_bar"]) == {"bracket", "sr0_daily", "sr0_annual", "days"}
    assert isinstance(body["open_runs"], list)
    assert body["pe_note"]


def test_equity_trades_suite_prop_and_analysis_of_the_run(client: Any, api_env: ApiEnv) -> None:
    # Act
    base = f"/api/v1/runs/{api_env.run_id}"
    equity = client.get(f"{base}/equity").json()
    page = client.get(f"{base}/trades", params={"offset": 1, "limit": 2}).json()
    suite = client.get(f"{base}/suite").json()
    prop = client.get(f"{base}/prop").json()
    analysis = client.get(f"{base}/analysis")
    too_many = client.get(f"{base}/trades", params={"limit": 1001})
    # Assert
    assert equity["source"] == "daily.parquet"
    assert all(isinstance(p["equity_cents"], int) for p in equity["points"])
    assert page["total"] == api_env.cli_json["trades"]
    assert len(page["rows"]) == min(2, max(0, page["total"] - 1))
    assert suite["suite"] is not None and "rolling_sharpe" in suite
    assert prop["plans"] == [] and prop["n"] == api_env.cli_json["n"]
    assert analysis.status_code == 200 and analysis.json()["errors"] == []
    assert analysis.json()["streaks"]["longest_win"] >= 0 and analysis.json()["by_month"]
    assert too_many.status_code == 422


def test_export_hands_out_the_saved_bytes(client: Any, api_env: ApiEnv) -> None:
    # Act
    response = client.get(f"/api/v1/runs/{api_env.run_id}/export")
    # Assert
    saved = (api_env.config.runs_dir / api_env.run_id / "result.json").read_bytes()
    assert response.status_code == 200
    assert response.content == saved
    assert response.headers["x-pfb-saved"] == "true"


def test_unknown_and_malformed_run_ids_are_refused(client: Any) -> None:
    # Act
    unknown = client.get("/api/v1/runs/synthetic-0000-nothing/equity")
    malformed = client.get("/api/v1/runs/.hidden/trades")
    other_kind = client.get("/api/v1/runs/notakind-1")
    # Assert
    assert unknown.status_code == 404 and unknown.json()["error"]["code"] == "RunNotFound"
    assert malformed.status_code == 409 and malformed.json()["error"]["code"] == "BadRunId"
    assert other_kind.status_code == 409


def test_catalogue_endpoints_answer(client: Any) -> None:
    # Act
    instruments = client.get("/api/v1/instruments").json()
    template = client.get("/api/v1/template").json()
    firms = client.get("/api/v1/firms")
    # Assert
    assert instruments["schema"] == "pfb.instruments/1"
    assert template["schema"] == "pfb.template/1"
    assert firms.status_code == 200


def test_windows_list_open_closed_and_missing_rows(client: Any) -> None:
    # Act
    body = client.get("/api/v1/windows", params={"root": ROOT}).json()
    unknown_root = client.get("/api/v1/windows", params={"root": "NOPE"})
    # Assert
    statuses = {r["status"] for r in body["rows"]}
    assert {"open", "closed", "missing"} <= statuses
    assert body["catalog_missing"] is None
    assert unknown_root.status_code == 422


def test_strategy_upload_saves_by_sha_and_refuses_bad_text(client: Any, api_env: ApiEnv) -> None:
    # Act
    saved = client.post("/api/v1/strategies", json={"text": TEMPLATE_TEXT})
    blank = client.post("/api/v1/strategies", json={"text": "   "})
    big = client.post("/api/v1/strategies", json={"text": "#" * (actions.MAX_UPLOAD_BYTES + 1)})
    extra = client.post("/api/v1/strategies", json={"text": "x = 1", "path": "/etc/passwd"})
    # Assert
    assert saved.status_code == 200
    assert saved.json()["sha256"] == api_env.sha256
    assert saved.json()["spec"]["root"] == ROOT
    assert blank.status_code == 422 and blank.json()["error"]["code"] == "BadRequest"
    assert big.status_code == 413 and big.json()["error"]["code"] == "UploadTooLarge"
    assert extra.status_code == 422


def test_a_prop_plan_row_carries_payouts_ends_and_the_raw_cents() -> None:
    # Arrange: a compact prop record as pfb prop writes it (made-up numbers)
    from pfb.api.routes_read import _plan_row

    doc = {
        "firm": "nofirm",
        "plan": "noplan",
        "size": "50k",
        "n_paths": 400,
        "seed": 11,
        "outputs": {"p_pass": {"value": 0.25, "se": 0.02}, "ev_per_purchase": {"value": -1234, "se": 50}},
        "payout_count": {"value": 1.5, "se": 0.1, "n": 400},
        "eval_ends": {"pass": 100, "breach": 300},
        "funded_ends": {"payout_limit": 40},
        "warnings": ["rule unknown, assumed: x"],
    }
    # Act
    row = _plan_row(doc)
    # Assert
    assert row["p_pass"] == 0.25 and row["p_pass_se"] == 0.02
    assert row["ev_per_purchase_cents"] == -1234
    assert row["payout_count"] == 1.5 and row["payout_count_se"] == 0.1
    assert row["eval_ends"] == {"pass": 100, "breach": 300} and row["funded_ends"] == {"payout_limit": 40}
    assert row["eval_price_cents"] is None
    assert row["warnings"] == ["rule unknown, assumed: x"]
