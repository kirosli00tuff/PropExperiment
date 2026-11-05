"""Stage E.36 P4.2 search proofs runner (ProofCoder; adapted from E.33's run_proofs33.py, sha256 4a0f4e98...).

Protocol v1.1 P4.2 and 0.4 (E.32 P4.2 read with S5 -> S_pool, N 838 -> 1038; "The synthetic proofs (P4.2) run at the
thresholds of P7.2"). Per seed: synth36 writes the synthetic tables under <proofs-dir>/seed<s>/ (null seeds 1-20,
planted 101-120; synth36's docstring states the generator), run_search36 runs S_pool x {F15, T30} x the 10 grid points
(20 configurations, 120 fits: P6.1 folds and embargo, P5 models, P3.5 EV rule, P3.8 simulation; at most 8 threads,
nice 10, DONE markers per configuration and fold), then select36 applies P8 (G1-G5 with the thresholds of P7.2 at
N = 1038, b_test from p7_final.py, the Tier A walk). After every seed the summary (B5_proofs.md and
<proofs-dir>/summary.json) is rewritten.

Run once per pipeline hash (E.33 READING R-L3, applied here as E33:R-L3): a run manifest pins the sha256 of every file
the proof run executes (the pipeline/ closure of the entry modules, p7_final.py and p7_thresholds.py, and every
repository module outside pipeline/ that the run imports: the harness functions and the E.31 library), the library
versions and uv.lock; a resume with other code or settings stops, and a rerun after a logged fix goes to a new
--proofs-dir with all 40 seeds (P4.2: "no seed is added, replaced or rerun on its own"). Resumable: synth/DONE, the
engine's DONE markers and selection.DONE are skipped on restart.

  uv run python run_proofs36.py                      # the 40 production seeds (the lead launches this)
  uv run python run_proofs36.py --seeds 9001 --kind planted --configs E36-LF15L100E --proofs-dir DIR --summary FILE
  uv run python run_proofs36.py --summary-only
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import statistics
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
for _p in (str(REPO), str(HERE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import select36  # noqa: E402
import synth36  # noqa: E402

DERIVED = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")
PROOFS_DIR = DERIVED / "proofs"
SUMMARY = HERE.parent / "B5_proofs.md"
RUNNER = HERE / "run_search36.py"
PRODUCTION_SEEDS = synth36.NULL_SEEDS + synth36.PLANTED_SEEDS
# READING ProofCoder-11: null and planted seeds alternate, so a run cut short leaves both proofs equally advanced
DEFAULT_SEED_ORDER = ",".join(f"{a},{b}" for a, b in zip(synth36.NULL_SEEDS, synth36.PLANTED_SEEDS, strict=True))
LABELS = ("F15", "T30")      # P7.1 label order inside S_pool: FH15 before TB30
IDS = tuple(f"E36-L{lab}{g}" for lab in LABELS for g in select36.GRID_ORDER)
N_PROOF = 1038                # P0.4: the proofs run at the thresholds of P7.2 (N = 1038)
NULL_FAIL_AT = 2              # P4.2: the null proof fails if Tier A is non-empty in 2 or more of 20 seeds
PLANTED_PASS_AT = 14          # P4.2: passes if Tier A is non-empty in at least 14 of 20 planted seeds (E33:R-L4)
HASHED = ("synth36.py", "select36.py", "run_proofs36.py", "search36.py", "run_search36.py", "cal36.py",
          "data36.py", "guard36.py")
P7_FILES = (REPO / "reports/stage_e32_briefs/protocol/p7_final.py",
            REPO / "reports/stage_e32_briefs/protocol/p7_thresholds.py")
PT = ZoneInfo("America/Vancouver")


def now() -> str:
    return datetime.now(PT).strftime("%Y-%m-%d %H:%M:%S %Z")


def log(msg: str) -> None:
    print(f"{now()} {msg}", flush=True)


def pipeline_closure(roots=("run_proofs36", "synth36", "select36", "search36", "run_search36")) -> list:
    """The pipeline/ modules the proofs execute: the roots and every pipeline/ module they import, transitively
    (the same AST walk as search36.pipeline_files, from the proof's own entry points)."""
    import ast
    seen: dict = {}
    todo = list(roots)
    while todo:
        name = todo.pop()
        path = HERE / f"{name}.py"
        if name in seen or not path.exists():
            continue
        seen[name] = path
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Import):
                todo += [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                todo.append(node.module.split(".")[0])
    return [seen[n] for n in sorted(seen)]


def repo_modules_outside_pipeline() -> list:
    """Repository files outside pipeline/ and .venv that this process has imported after loading every entry module
    (screening/, funnel/, the E.31 library, p7 files): READING ProofCoder-8, a stricter run-once pin than E.33's."""
    import importlib
    for name in ("synth36", "select36", "search36", "run_search36", "cal36", "data36", "guard36"):
        importlib.import_module(name)
    synth36.load_calendar(1)          # cal36's lazy imports of the E.31 library happen on first use
    out = set()
    for mod in list(sys.modules.values()):
        f = getattr(mod, "__file__", None)
        if not f:
            continue
        p = Path(f).resolve()
        try:
            rel = p.relative_to(REPO)
        except ValueError:
            continue
        if rel.parts[0] == ".venv" or p.parent == HERE or HERE in p.parents or p.suffix != ".py":
            continue
        out.add(p)
    return sorted(out)


def code_hashes() -> dict:
    files = pipeline_closure()
    missing = set(HASHED) - {f.name for f in files}
    if missing:
        raise RuntimeError(f"pipeline files not found: {sorted(missing)}")
    out = {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
    for f in list(P7_FILES) + repo_modules_outside_pipeline():
        out[str(f.relative_to(REPO))] = hashlib.sha256(f.read_bytes()).hexdigest()
    return dict(sorted(out.items()))


def run_versions() -> dict:
    """Library versions and the uv.lock sha256 (run_search36.versions(); E.33 ProofReview SF2)."""
    import run_search36
    return run_search36.versions()


def parse_seeds(text: str) -> list:
    out = []
    for part in text.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def check_manifest(pdir: Path, seeds: list, args, ids=IDS) -> dict:
    """[quote removed: 18 words]"""
    path = pdir / "run_manifest.json"
    import search36
    cur = {"code_sha256": code_hashes(), "engine_pipeline_sha": search36.PIPELINE_SHA,
           "versions": run_versions(), "n": args.n, "n_oof": args.n_oof, "ids": list(ids),
           "plant_beta": synth36.PLANT_BETA, "plant_feature": synth36.PLANT_FEATURE,
           "generator_constants": json.loads(json.dumps(synth36.generator_constants()))}
    if path.exists():
        old = json.loads(path.read_text())
        diff = sorted(k for k in cur if old.get(k) != cur[k])
        if diff:
            raise SystemExit(f"refused: {path} was written by other code or settings ({diff}); a rerun after a "
                             "logged fix goes to a new --proofs-dir (P4.2)")
        old.setdefault("starts", []).append({"time": now(), "seeds": seeds, "pid": os.getpid()})
        out = old
    else:
        out = dict(cur, created=now(), starts=[{"time": now(), "seeds": seeds, "pid": os.getpid()}])
    pdir.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(out, indent=1, sort_keys=True))
    tmp.replace(path)
    return out


def wait_window() -> None:
    import run_search36
    while run_search36.in_collector_window():
        log("collector window 15:30-16:00 PT: waiting")
        time.sleep(30)


def fold_seconds(root: Path, cid: str) -> list:
    """Per-fold fit seconds from the engine's fold DONE markers (timing report only)."""
    import search36
    out = []
    for k in range(1, search36.N_FOLDS + 1):
        p = search36.fold_paths(root, cid, k)["done"]
        out.append(json.loads(p.read_text()).get("seconds") if p.exists() else None)
    return out


def run_seed(seed: int, kind: str, pdir: Path, args, ids=IDS) -> dict:
    root = pdir / f"seed{seed}"
    timing_path = root / "proof_timing.json"
    timing = json.loads(timing_path.read_text()) if timing_path.exists() else {}
    if (root / "selection.DONE").exists():
        log(f"seed {seed}: selection DONE, skipped")
        return timing
    wait_window()
    t0 = time.time()
    man = synth36.write_seed(seed, root, kind, args.n_oof)
    timing.setdefault("generate_s", man.get("seconds"))
    root.mkdir(parents=True, exist_ok=True)
    ids_file = root / "ids.txt"
    ids_file.write_text("\n".join(ids) + "\n")
    cmd = [sys.executable, str(RUNNER), "--root", str(root), "--ids-file", str(ids_file),
           "--max-procs", str(args.max_procs), "--lgbm-threads", str(args.lgbm_threads),
           "--expected-n", "0" if args.n_oof else str(select36.T_DISC)]
    log(f"seed {seed} ({kind}): search {' '.join(cmd[1:])}")
    t1 = time.time()
    rc = subprocess.call(cmd, cwd=str(REPO))
    timing.setdefault("search_runs", []).append({"start": t1, "end": time.time(), "rc": rc})
    timing_path.parent.mkdir(parents=True, exist_ok=True)
    timing_path.write_text(json.dumps(timing, indent=1))
    if rc != 0:
        raise SystemExit(f"seed {seed}: run_search36 exited {rc}; stopping (see {root}/search/_logs)")
    dates, sigma, configs = select36.load_root(root, list(ids))
    res = select36.select(configs, dates, sigma, args.n, strict=args.n_oof is None)
    res["seed"], res["kind"] = seed, kind
    tmp = root / "selection.json.tmp"
    tmp.write_text(json.dumps(res, indent=1, sort_keys=True, default=float))
    tmp.replace(root / "selection.json")
    timing.update({"total_s": time.time() - t0, "search_s": sum(r["end"] - r["start"] for r in timing["search_runs"]),
                   "fold_seconds": {cid: fold_seconds(root, cid) for cid in ids}, "done": now()})
    timing_path.write_text(json.dumps(timing, indent=1))
    (root / "selection.DONE").write_text(json.dumps({"time": now(), "tier_a": res["tier_a"],
                                                     "select36_sha256": code_hashes()["select36.py"]}))
    log(f"seed {seed}: Tier A {res['tier_a']}; best {res['best_config']} SR_d {res['best_sharpe']}")
    return timing


# ---------------------------------------------------------------- summary (B5_proofs.md, summary.json)
def _load(pdir: Path, seed: int) -> dict | None:
    root = pdir / f"seed{seed}"
    if not (root / "selection.DONE").exists():
        return None
    sel = json.loads((root / "selection.json").read_text())
    oracle = root / "synth" / "oracle.json"
    timing = root / "proof_timing.json"
    return {"sel": sel, "oracle": json.loads(oracle.read_text()) if oracle.exists() else None,
            "timing": json.loads(timing.read_text()) if timing.exists() else {}}


def failed_fits(pdir: Path, seed: int, sel: dict) -> dict:
    """{config: [failed folds]} of one seed (stats.json errors of the failed configurations; E.33 ProofReview SF1)."""
    out = {}
    for r in sel["configs"]:
        if r["failed"]:
            stats = pdir / f"seed{seed}" / "search" / r["config"] / "stats.json"
            errs = json.loads(stats.read_text()).get("errors", {}) if stats.exists() else {}
            out[r["config"]] = sorted(int(k) for k in errs)
    return out


def _fmt(v, nd: int = 4) -> str:
    return "n/a" if v is None else f"{v:.{nd}f}"


def _short(cid: str) -> str:
    return cid.split("-", 1)[1]


def seed_record(pdir: Path, seed: int, d: dict) -> dict:
    sel = d["sel"]
    return {"seed": seed, "kind": sel.get("kind"), "tier_a": sel["tier_a"], "failed": d["failed"],
            "best_config": sel["best_config"], "best_sharpe": sel["best_sharpe"],
            "funnel": sel["funnel"], "oracle_sharpe": d["oracle"]["sharpe"] if d["oracle"] else None,
            "b_test": sel.get("b_test"), "n_trials": sel.get("n_trials"),
            "search_s": d["timing"].get("search_s"), "generate_s": d["timing"].get("generate_s")}


def _seed_rows(pdir: Path, seeds: list, with_oracle: bool) -> tuple:
    rows, loaded = [], {}
    for s in seeds:
        d = _load(pdir, s)
        if d is None:
            rows.append(f"| {s} | not run | | | | | |" + (" |" if with_oracle else ""))
            continue
        d["failed"] = failed_fits(pdir, s, d["sel"])
        loaded[s] = d
        sel = d["sel"]
        fun = sel["funnel"]["in_order"]
        fun_txt = " / ".join(str(fun[k]) for k in fun)
        alone = " / ".join(str(v) for v in sel["funnel"]["alone"].values())
        tier = ", ".join(_short(c) for c in sel["tier_a"]) or "-"
        best = _short(sel["best_config"]) if sel["best_config"] else "-"
        cells = [str(s), tier, f"failed fits: {len(d['failed'])}", best, _fmt(sel["best_sharpe"]),
                 f"{fun_txt} (alone {alone})"]
        if with_oracle:
            cells.insert(5, _fmt(d["oracle"]["sharpe"]) if d["oracle"] else "n/a")
        mins = d["timing"].get("search_s")
        cells.append(f"{mins / 60:.1f}" if mins else "n/a")
        rows.append("| " + " | ".join(cells) + " |")
    return rows, loaded


def null_sharpe_sd(loaded: dict) -> dict:
    """SD of the 400 null daily Sharpes, each centred on its configuration's mean over the seeds (P4.2). Centring
    removes one degree of freedom per configuration, so sqrt(k / (k - 1)) x the population SD is printed too
    (E.33 ProofReview N2); under independence the centred population SD has reference sqrt(19/20) x 0.0354 = 0.0345."""
    per_cfg: dict = {}
    for d in loaded.values():
        for r in d["sel"]["configs"]:
            if r["defined"]:
                per_cfg.setdefault(r["config"], []).append((r["sharpe"], r["constant"]))
    dev_all, dev_live, df_all, df_live = [], [], 0, 0
    for vals in per_cfg.values():
        mu = statistics.fmean(v for v, _ in vals)
        dev_all += [v - mu for v, _ in vals]
        df_all += len(vals) - 1
        live = [v for v, c in vals if not c]
        if len(live) >= 2:
            mu_l = statistics.fmean(live)
            dev_live += [v - mu_l for v in live]
            df_live += len(live) - 1

    def sd(dev, df):
        if len(dev) < 2 or df < 1:
            return None, None
        p = statistics.pstdev(dev)
        return p, (sum(x * x for x in dev) / df) ** 0.5
    sd_all, sd_all_df = sd(dev_all, df_all)
    sd_live, sd_live_df = sd(dev_live, df_live)
    return {"n_all": len(dev_all), "sd_all": sd_all, "sd_all_df": sd_all_df, "n_live": len(dev_live),
            "sd_live": sd_live, "sd_live_df": sd_live_df,
            "n_constant": sum(1 for vals in per_cfg.values() for _, c in vals if c), "reference": 1 / 796 ** 0.5}


def _failed_lines(loaded: dict) -> list:
    bad = {s: d["failed"] for s, d in loaded.items() if d["failed"]}
    if not bad:
        return ["- Seeds with at least one failed configuration (P5): 0."]
    detail = "; ".join(f"seed {s}: " + ", ".join(f"{_short(c)} folds {f}" for c, f in cf.items())
                       for s, cf in bad.items())
    return [f"- Seeds with at least one failed configuration (P5): {len(bad)} ({detail})."]


def _header(pdir: Path, man: dict, ids) -> list:
    writer_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    man_sha = man.get("code_sha256", {}).get("run_proofs36.py")
    return ["# Stage E.36 B5 synthetic search proofs (protocol v1.1 P4.2)", "",
            f"Written {now()} by run_proofs36.py from {pdir}. Thresholds at N = {man.get('n', N_PROOF)} (P0.4: the "
            f"[quote removed: 16 words]"
            f"({len(ids)} per seed, {6 * len(ids)} fits). Plant: {synth36.PLANT_FEATURE} (OFI_5, the lead's "
            f"declaration), beta = {man.get('plant_beta', synth36.PLANT_BETA)} ticks per minute per unit of the "
            f"latent z (synth36; generator equations in synth36.py's docstring and ProofCoder_calibration.json). "
            f"[quote removed: 17 words]"
            f"[quote removed: 17 words]"
            f"[quote removed: 17 words]"
            f"class-level means) is a calibration anchor, not a ceiling (E.33 ProofReview N3). P4.2's figures after "
            f"[quote removed: 25 words]"
            f"rate of 0.05 (binomial, independent of N); P7.2's joint select-and-pass probability 0.898 and "
            f"[quote removed: 19 words]"
            f"1038 the proofs are not rerun (E.32 P4.2).",
            "", f"Code sha256 (run manifest): `{json.dumps(man.get('code_sha256', {}), sort_keys=True)}`",
            f"Engine PIPELINE_SHA (manifest): `{man.get('engine_pipeline_sha')}`; versions (manifest): "
            f"`{json.dumps(man.get('versions', {}), sort_keys=True)}`",
            f"run_proofs36.py that wrote this summary: `{writer_sha}`"
            + ("" if writer_sha == man_sha else f" (DIFFERS from the manifest's `{man_sha}`)"),
            "Starts (manifest): " + "; ".join(f"{st['time']} seeds {st['seeds']}" for st in man.get("starts", [])),
            "",
            "[quote removed: 17 words]"
            "series); the best configuration over all (P8 total order, gates ignored, among configurations that "
            "[quote removed: 20 words]"
            "search wall minutes.",
            "[quote removed: 16 words]"
            "[quote removed: 18 words]"
            "[quote removed: 17 words]"
            "counts are printed.", ""]


def write_summary(pdir: Path, path: Path, null_seeds: list, planted_seeds: list, ids=IDS) -> dict:
    man_path = pdir / "run_manifest.json"
    man = json.loads(man_path.read_text()) if man_path.exists() else {}
    out = _header(pdir, man, ids)
    js: dict = {"written": now(), "proofs_dir": str(pdir), "n": man.get("n", N_PROOF), "ids": list(ids),
                "plant_feature": synth36.PLANT_FEATURE, "plant_beta": man.get("plant_beta"),
                "code_sha256": man.get("code_sha256"), "engine_pipeline_sha": man.get("engine_pipeline_sha"),
                "versions": man.get("versions"), "starts": man.get("starts"), "seeds": {}}
    if null_seeds:
        rows, loaded = _seed_rows(pdir, null_seeds, False)
        out += ["## Null seeds", "", "[quote removed: 18 words]",
                "|---|---|---|---|---|---|---|"] + rows
        nonempty = {s for s, d in loaded.items() if d["sel"]["tier_a"]}
        failed = {s for s, d in loaded.items() if d["failed"]}
        best = sorted(d["sel"]["best_sharpe"] for d in loaded.values() if d["sel"]["best_sharpe"] is not None)
        sd = null_sharpe_sd(loaded)
        out += ["", f"- Seeds run: {len(loaded)} of {len(null_seeds)}. Tier A non-empty: {len(nonempty)}; seeds "
                f"with any failed configuration: {len(failed)}; counted against the null proof (either): "
                f"{len(nonempty | failed)} (P4.2 criterion: the null proof fails at {NULL_FAIL_AT} or more of 20)."]
        out += _failed_lines(loaded)
        out += [f"- Best SR_d over seeds: min {_fmt(best[0] if best else None)}, median "
                f"{_fmt(statistics.median(best) if best else None)}, max {_fmt(best[-1] if best else None)}; "
                f"values {[round(b, 4) for b in best]}.",
                f"- SD of the null daily Sharpes centred on each configuration's mean: {_fmt(sd['sd_all'])} "
                f"(df-corrected {_fmt(sd['sd_all_df'])}) over {sd['n_all']} (all series; {sd['n_constant']} "
                f"constant no-trade series count as 0) and {_fmt(sd['sd_live'])} (df-corrected "
                f"{_fmt(sd['sd_live_df'])}) over {sd['n_live']} non-constant series; reference 1/sqrt(796) = 0.0354 "
                f"(0.0345 for the uncorrected centred SD over 20 seeds).", ""]
        js["null"] = {"seeds_run": sorted(loaded), "tier_a_nonempty": sorted(nonempty),
                      "seeds_with_failed_config": sorted(failed), "counted_against": len(nonempty | failed),
                      "criterion": f"the null proof fails at {NULL_FAIL_AT} or more of 20 (P4.2)",
                      "best_sharpes": best, "centred_sharpe_sd": sd}
        js["seeds"].update({str(s): seed_record(pdir, s, d) for s, d in loaded.items()})
    if planted_seeds:
        rows, loaded = _seed_rows(pdir, planted_seeds, True)
        out += ["## Planted seeds", "",
                "[quote removed: 22 words]",
                "|---|---|---|---|---|---|---|---|"] + rows
        nonempty = {s for s, d in loaded.items() if d["sel"]["tier_a"]}
        failed = {s for s, d in loaded.items() if d["failed"]}
        per_cfg: dict = {c: 0 for c in ids}
        for d in loaded.values():
            for c in d["sel"]["tier_a"]:
                per_cfg[c] = per_cfg.get(c, 0) + 1
        orc = [d["oracle"]["sharpe"] for d in loaded.values() if d["oracle"]]
        out += ["", f"- Seeds run: {len(loaded)} of {len(planted_seeds)}. Tier A non-empty: {len(nonempty)}; "
                f"seeds with any failed configuration: {len(failed)}; pass count (Tier A non-empty and no failed "
                f"configuration): {len(nonempty - failed)} (P4.2 criterion: passes at {PLANTED_PASS_AT} or more "
                f"of 20)."]
        out += _failed_lines(loaded)
        out += [f"[quote removed: 16 words]"
                f"(calibrated target 0.35 in expectation).",
                "- Seeds in which each configuration entered Tier A: "
                + ", ".join(f"{_short(c)} {n}" for c, n in per_cfg.items()), ""]
        js["planted"] = {"seeds_run": sorted(loaded), "tier_a_nonempty": sorted(nonempty),
                         "seeds_with_failed_config": sorted(failed), "pass_count": len(nonempty - failed),
                         "criterion": f"the planted proof passes at {PLANTED_PASS_AT} or more of 20 (P4.2, E33:R-L4)",
                         "best_vs_oracle": [{"seed": s, "best_config": d["sel"]["best_config"],
                                             "best_sharpe": d["sel"]["best_sharpe"],
                                             "oracle_sharpe": d["oracle"]["sharpe"] if d["oracle"] else None}
                                            for s, d in sorted(loaded.items())],
                         "oracle_mean": statistics.fmean(orc) if orc else None, "tier_a_counts": per_cfg}
        js["seeds"].update({str(s): seed_record(pdir, s, d) for s, d in loaded.items()})
    for p, text in ((path, "\n".join(out) + "\n"), (pdir / "summary.json", json.dumps(js, indent=1, sort_keys=True,
                                                                                        default=float))):
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(p.name + ".tmp")
        tmp.write_text(text)
        tmp.replace(p)
    return js


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--seeds", default=DEFAULT_SEED_ORDER, help="default: the 40 interleaved, 1, 101, 2, 102, ...")
    ap.add_argument("--kind", choices=("null", "planted"), help="required for non-proof seeds")
    ap.add_argument("--configs", nargs="+", help="test seeds only: a subset of the 20 proof configurations")
    ap.add_argument("--proofs-dir", type=Path, default=PROOFS_DIR)
    ap.add_argument("--max-procs", type=int, default=8)
    ap.add_argument("--lgbm-threads", type=int, choices=(4, 8), default=4)
    ap.add_argument("--n", type=int, default=N_PROOF)
    ap.add_argument("--n-oof", type=int, help="tests only: the first N OOF dates")
    ap.add_argument("--summary", type=Path)
    ap.add_argument("--summary-only", action="store_true")
    ap.add_argument("--allow-partial", action="store_true", help="run a subset of the 40 production seeds")
    args = ap.parse_args(argv)
    seeds = parse_seeds(args.seeds)
    prod = [s for s in seeds if s in PRODUCTION_SEEDS]
    if prod and len(prod) != len(seeds):
        raise SystemExit("refused: production and test seeds in one run")
    if prod and (args.n_oof or args.kind or args.n != N_PROOF or args.configs):
        raise SystemExit("refused: production seeds run at full size, their own kind, all 20 configurations and "
                         f"N {N_PROOF} only")
    if prod and sorted(prod) != sorted(PRODUCTION_SEEDS) and not args.allow_partial:
        raise SystemExit("refused: the 40 production seeds run together (P4.2); --allow-partial to override")
    if not prod and (args.summary is None or args.summary.resolve() == SUMMARY.resolve()):
        raise SystemExit("refused: test seeds need their own --summary path")
    if not prod and args.proofs_dir.resolve() == PROOFS_DIR.resolve():
        raise SystemExit("refused: test seeds need their own --proofs-dir (the production manifest lives in "
                         f"{PROOFS_DIR})")
    ids = tuple(args.configs) if args.configs else IDS
    if not set(ids) <= set(IDS) or len(set(ids)) != len(ids):
        raise SystemExit(f"refused: --configs must be distinct members of {IDS}")
    ids = tuple(c for c in IDS if c in ids)     # P7.1 order
    summary = args.summary or SUMMARY
    kinds = {s: (args.kind or synth36.kind_of_seed(s)) for s in seeds}
    null_seeds = [s for s in seeds if kinds[s] == "null"]
    planted_seeds = [s for s in seeds if kinds[s] == "planted"]
    if args.summary_only:
        write_summary(args.proofs_dir, summary, null_seeds, planted_seeds, ids)
        return 0
    if not 1 <= args.max_procs <= 8:
        raise SystemExit("--max-procs must be 1..8 (P5 thread cap)")
    if os.nice(0) < 10:
        os.nice(10 - os.nice(0))
    for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[var] = "1"
    check_manifest(args.proofs_dir, seeds, args, ids)
    log(f"proofs: seeds {seeds} under {args.proofs_dir}; {len(ids)} configurations; max-procs {args.max_procs}, "
        f"lgbm threads {args.lgbm_threads}; N {args.n}; beta {synth36.PLANT_BETA}")
    for s in seeds:
        run_seed(s, kinds[s], args.proofs_dir, args, ids)
        write_summary(args.proofs_dir, summary, null_seeds, planted_seeds, ids)
    log(f"all seeds done; summary {summary} and {args.proofs_dir / 'summary.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
