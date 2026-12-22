"""The code-change refusal on every path (runner, app, CLI, MCP): after an edit under src/pfb, a trial of a
hypothesis whose earlier trials all ran other code is refused before begin (CodeChanged, nothing appended)
unless the override is given (runner/app/MCP allow_code_change, CLI --allow-code-change).
Temporary ledgers only."""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path

import pytest
from registry_env import ENGINE_REL, HYPOTHESIS_REL, STRATEGY_REL, Env  # pyright: ignore[reportMissingImports]
from trial_support import FakeTrialEngine, kinds  # pyright: ignore[reportMissingImports]
from typer.testing import CliRunner

import pfb.cli.registry_cmd as registry_cmd
import pfb.cli.run_cmd as run_cmd
import pfb.runner.api as runner_api
from pfb import app as service
from pfb.cli.main import app as cli_app
from pfb.registry.api import code_sha256, register_hypothesis
from pfb.registry.errors import CodeChanged

cli = CliRunner()
TRIAL = ["run", STRATEGY_REL, "--kind", "trial", "--hypothesis", HYPOTHESIS_REL, "--param", "a=2", "--json"]


@pytest.fixture
def changed(genesis_env: Env, monkeypatch: pytest.MonkeyPatch) -> Iterator[Env]:
    """H1 registered, one trial run at the first code, then a committed edit under src/pfb."""
    env = genesis_env
    env.write(HYPOTHESIS_REL, env.hypothesis_text())
    env.commit()
    register_hypothesis(env.repo / HYPOTHESIS_REL, env.config, env.facts())
    env.checkpoint()
    deps = FakeTrialEngine().deps(env)
    monkeypatch.setattr(registry_cmd, "registry_config", lambda _: env.config)
    monkeypatch.setattr(registry_cmd, "default_deps", lambda *_: deps)
    monkeypatch.setattr(runner_api, "default_deps", lambda *_: deps)
    monkeypatch.setattr(run_cmd, "default_deps", lambda *_: deps)
    monkeypatch.chdir(env.repo)
    with service.using(deps=deps, runs_dir=env.repo / "runs"):
        assert service.run_backtest(STRATEGY_REL, kind="trial", hypothesis=HYPOTHESIS_REL,
                                    params={"a": 2})["status"] == "ok"  # fmt: skip
        env.write(ENGINE_REL, "v = 2  # an edit under src/pfb\n")
        env.commit()
        yield env


AFTER_FIRST = ["genesis", "hypothesis", "trial", "result"]


def test_the_runner_refuses_then_allows(changed: Env) -> None:
    deps = runner_api.default_deps()
    kwargs = {"kind": "trial", "hypothesis_path": Path(HYPOTHESIS_REL), "deps": deps,
              "runs_dir": changed.repo / "runs", "params": {"a": 2}}  # fmt: skip
    with pytest.raises(CodeChanged):
        runner_api.run(changed.repo / STRATEGY_REL, **kwargs)
    assert kinds(changed) == AFTER_FIRST
    outcome = runner_api.run(changed.repo / STRATEGY_REL, allow_code_change=True, **kwargs)
    assert outcome.begin_record["code_sha256"] == code_sha256(changed.config.code_root)


def test_the_app_refuses_with_code_changed_then_allows(changed: Env) -> None:
    with pytest.raises(service.Refused) as caught:
        service.run_backtest(STRATEGY_REL, kind="trial", hypothesis=HYPOTHESIS_REL, params={"a": 2})
    assert caught.value.code == "CodeChanged"
    assert kinds(changed) == AFTER_FIRST
    doc = service.run_backtest(STRATEGY_REL, kind="trial", hypothesis=HYPOTHESIS_REL, params={"a": 2},
                               allow_code_change=True)  # fmt: skip
    assert doc["status"] == "ok" and doc["n_added"] == 1


def test_the_cli_exits_2_then_runs_with_the_flag(changed: Env) -> None:
    res = cli.invoke(cli_app, TRIAL)
    assert res.exit_code == 2, res.output
    assert json.loads(res.stdout)["error"]["code"] == "CodeChanged"
    assert kinds(changed) == AFTER_FIRST
    res = cli.invoke(cli_app, [*TRIAL, "--allow-code-change"])
    assert res.exit_code == 0, res.output
    assert json.loads(res.stdout)["status"] == "ok"


def test_the_mcp_tool_refuses_then_allows(changed: Env) -> None:
    from pfb.mcp import server

    out = server.run_backtest(STRATEGY_REL, "trial", hypothesis=HYPOTHESIS_REL, params={"a": 2})
    assert out["status"] == "refused" and out["error"]["code"] == "CodeChanged"
    assert kinds(changed) == AFTER_FIRST
    out = server.run_backtest(STRATEGY_REL, "trial", hypothesis=HYPOTHESIS_REL, params={"a": 2},
                              allow_code_change=True)  # fmt: skip
    assert out["status"] == "ok"
