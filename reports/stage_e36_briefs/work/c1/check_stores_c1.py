"""Lead, session 12, C1: R-S9-3 and R-S12-3. Checks the final stores against their manifests and writes sha256 lists.
Counts and hashes only: no value of any table is read here."""
import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

os.nice(10)
W = Path("reports/stage_e36_briefs/work")
sys.path[:0] = [str(W / "pipeline")]
import build_features36 as bf  # noqa: E402
import build_labels36 as bl  # noqa: E402

PT = ZoneInfo("America/Vancouver")
D = Path("/mnt/large-storage/market_data/PropExperiment/derived/e36")
L, F = D / "labels/04a866e75225", D / "features/bf1ff5ecb006"
LABELS = ("F15", "F30", "F60", "T15", "T30")
problems = []


def stamp(ts: float) -> str:
    return datetime.fromtimestamp(ts, PT).strftime("%F %T %Z")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


man = json.loads((L / "manifest.json").read_text())
sha12, shas = bl.code_identity()
print("label code_identity", sha12, "manifest", man["code_sha12"], "code files equal", shas == man["code_files"],
      len(shas), "files; sigma_source", man["sigma_source"])
if sha12 != "04a866e75225" or man["code_sha12"] != sha12 or shas != man["code_files"]:
    problems.append("label code identity differs from the manifest")
fman = json.loads((F / "manifest.json").read_text())
print("feature code_sha12", bf.code_sha12(), "manifest", fman["code_sha12"])
if bf.code_sha12() != "bf1ff5ecb006" or fman["code_sha12"] != "bf1ff5ecb006":
    problems.append("feature code identity differs from the manifest")

dates = sorted(p.stem for p in F.glob("*.parquet"))
lab_files, n_done = [L / "manifest.json"], 0
for lab in LABELS:
    tables = sorted((L / lab).glob("*.parquet"))
    if [p.stem for p in tables] != dates:
        problems.append(f"{lab}: table dates differ from the feature dates")
    for t in tables:
        done = json.loads((L / lab / "_done" / f"{t.stem}.DONE").read_text())
        want_sigma = man["sigma_source"] if lab.startswith("T") else None
        if done.get("code_sha12") != sha12 or done.get("sigma_source") != want_sigma:
            problems.append(f"{lab}/{t.stem}: DONE {done.get('code_sha12')} {done.get('sigma_source')}")
        n_done += 1
        lab_files += [t, L / lab / "_excl" / f"{t.stem}.json", L / lab / "_done" / f"{t.stem}.DONE"]
print("label tables", n_done, "dates", len(dates), "files listed", len(lab_files))
feat_files = [F / "manifest.json"] + sorted(F.glob("*.parquet")) + sorted((F / "_day").glob("*.json"))
print("feature files listed", len(feat_files))

cmp_lab = W / "lead_s7/compare_r5labfull.log"
newest_lab = max(p.stat().st_mtime for p in lab_files)
newest_feat = max(p.stat().st_mtime for p in feat_files)
print("newest label file", stamp(newest_lab), "| r5labfull compare log", stamp(cmp_lab.stat().st_mtime))
print("newest feature file", stamp(newest_feat), "| newest label file later than compare:",
      newest_lab > cmp_lab.stat().st_mtime)
if newest_lab > cmp_lab.stat().st_mtime or newest_feat > cmp_lab.stat().st_mtime:
    problems.append("a table is newer than the r5labfull compare")

for name, files in (("labels_04a866e75225", lab_files), ("features_bf1ff5ecb006", feat_files)):
    out = W / "c1" / f"{name}.sha256"
    out.write_text("".join(f"{sha(p)}  {p}\n" for p in files))
    print(out, "lines", len(files), "sha256", sha(out))
print("problems", len(problems))
for p in problems[:20]:
    print(" ", p)
sys.exit(1 if problems else 0)
