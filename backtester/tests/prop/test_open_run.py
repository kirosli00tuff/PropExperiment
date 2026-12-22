"""`pfb prop` refuses the folder of a run whose ledger has a begin record and no
result record (a crash after begin, a killed dashboard trial). The runner writes a folder only after the
result record, so such a folder was made by hand. Temporary ledgers only."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from pfb.prop import service

RUN_ID = "trial-20261119T000000000000Z-deadbeef"


def _open_run(tmp_path: Path) -> Path:
    ledger = tmp_path / "registry.jsonl"
    hyp = {"kind": "hypothesis", "hypothesis_id": "h_x", "secondary": {"prop_plans": [], "prop_mc": 1,
                                                                      "prop_seed": 1}}  # fmt: skip
    begin = {"kind": "trial", "run_id": RUN_ID, "root": "MNQ", "hypothesis_id": "h_x"}
    ledger.write_text(json.dumps(hyp) + "\n" + json.dumps(begin) + "\n")
    run_dir = tmp_path / "runs" / RUN_ID
    run_dir.mkdir(parents=True)
    (run_dir / "summary.json").write_text(json.dumps({"root": "MNQ"}))  # hand-made: the runner wrote nothing
    return ledger


def test_prop_refuses_a_folder_of_a_run_without_a_result_record(tmp_path: Path) -> None:
    ledger = _open_run(tmp_path)
    with pytest.raises(service.PropRefused) as info:
        service.resolve_source(RUN_ID, tmp_path / "runs", ledger, None)
    assert info.value.error == "RunNotFinished"
    assert "no result record" in info.value.reason
