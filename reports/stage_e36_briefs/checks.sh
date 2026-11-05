#!/usr/bin/env bash
# Stage E.36 start and end checks (adapted from reports/stage_e34_briefs/checks.sh). Usage: checks.sh <label>.
# Keys are checked by NAME only: the value is never read into a variable, printed or logged.
set -u
cd "$(dirname "$0")/../.."
H=2e908c81e01d0aad835b30ab7b95f628182666dd8d76301cdd4ea465bb41edd1
SCR=/tmp/claude-1000/-home-kiros-li-Documents-GitHub-PropExperiment/f7d6621d-9f46-492a-af53-fda3f20c9c48/scratchpad
mkdir -p "$SCR"
echo "# E.36 checks: ${1:-?}"
echo "\$ date"; TZ=America/Vancouver date
echo "\$ git status --short"; git status --short
echo "\$ git status --short | wc -l"; git status --short | wc -l
echo "\$ git log --oneline -3"; git log --oneline -3
echo "\$ uv run python -m data.holdout status (keys)"
uv run python -m data.holdout status 2>/dev/null | python3 -c '
import json,sys
d=json.load(sys.stdin)
def walk(o,p=""):
    if isinstance(o,dict):
        if "all_ok" in o and "unlocks_logged" in o:
            print(p or "top", "all_ok", o["all_ok"], "unlocks_logged", o["unlocks_logged"], "unlock_log_ok", o.get("unlock_log_ok"))
        for k,v in o.items(): walk(v,k)
walk(d)'
echo "\$ uv run python reports/stage_e32_briefs/seal/soy_test_seal.py status (keys)  [the E.32 test seal]"
uv run python reports/stage_e32_briefs/seal/soy_test_seal.py status 2>/dev/null | python3 -c 'import json,sys; d=json.load(sys.stdin); print("soy test", {k: d[k] for k in ("state","files_sealed","files_ok","plaintext_in_window_present","unlocks_logged","all_ok")})'
P=$(mktemp -d "$SCR/pyc.XXXXXX")
echo "\$ guard33.py dry-check  [E.33 test-seal read guard: must refuse every forbidden read]"
(cd reports/stage_e33_briefs/work/pipeline && PYTHONPYCACHEPREFIX=$P uv run python guard33.py dry-check 2>&1 | tail -1; echo "rc=${PIPESTATUS[0]}")
echo "[quote removed: 19 words]"
PYTHONPYCACHEPREFIX=$P uv run python reports/stage_e36_briefs/seal_probe36.py 2>&1; echo "rc=$?"
if [ -f reports/stage_e36_briefs/work/pipeline/guard36.py ]; then
  echo "\$ guard36.py dry-check  [E.36 read guard]"
  (cd reports/stage_e36_briefs/work/pipeline && PYTHONPYCACHEPREFIX=$P uv run python guard36.py dry-check 2>&1 | tail -1; echo "rc=${PIPESTATUS[0]}")
fi
echo "\$ wc -c REGISTRATION.md"; wc -c REGISTRATION.md
echo "\$ uv run python -m screening.harness_freeze verify --expected $H"
PYTHONPYCACHEPREFIX=$P uv run python -m screening.harness_freeze verify --expected "$H" 2>&1 | tail -3
echo "\$ ledger"; wc -l < ledger/databento_spend.jsonl | sed 's/$/ ledger\/databento_spend.jsonl/'; sha256sum ledger/databento_spend.jsonl | cut -d' ' -f1
echo "\$ ledger total per account (SpendGate.account_spent_usd)"
PYTHONPYCACHEPREFIX=$P uv run python -c '
from data.config import ACCOUNTS
from data.spend_gate import SpendGate
for a in sorted(ACCOUNTS):
    g=SpendGate(session_id="e36-checks-readonly", account=a)
    s=g.account_spent_usd()
    print(f"{a}: spent {s:.6f} cap {g.account_cap_usd:.2f} headroom {g.account_cap_usd-s:.6f}")
'
echo "\$ trial registry: current_n and last entry (N)"
PYTHONPYCACHEPREFIX=$P uv run python -c '
import json
from screening import trial_registry as tr
rows=[json.loads(l) for l in open("ledger/trial_registrations.jsonl")]
last=rows[-1]
print("current_n", tr.current_n(), "| registrations", len(rows), "| last", last["entry_id"], last["n_before"], "->", last["n_after"], last["time_local"])
'
echo "\$ wc -l ledger/trial_registrations.jsonl; sha256sum"; wc -l < ledger/trial_registrations.jsonl; sha256sum ledger/trial_registrations.jsonl | cut -d' ' -f1
if [ -f ledger/trial_amendments.jsonl ]; then echo "\$ ledger/trial_amendments.jsonl (lines, sha256)"; wc -l < ledger/trial_amendments.jsonl; sha256sum ledger/trial_amendments.jsonl | cut -d' ' -f1; fi
for K in DATABENTO_API_KEY DATABENTO_API_KEY2 DATABENTO_API_KEY3 DATABENTO_API_KEY4; do
  if grep -q "^${K}=..*" .env 2>/dev/null; then echo ".env ${K}: present (non-empty)"; elif grep -q "^${K}=" .env 2>/dev/null; then echo ".env ${K}: present (empty)"; else echo ".env ${K}: absent"; fi
done
echo "\$ sha256sum reports/stage_e34_zl_protocol.md  (v1.0 expected 46556059b09b831794884514ef989a4b1b29909595157bf59daa04883ea0213b)"
sha256sum reports/stage_e34_zl_protocol.md
if [ -f reports/stage_e34_zl_protocol_v1.0.md ]; then sha256sum reports/stage_e34_zl_protocol_v1.0.md; fi
echo "\$ sha256sum -c reports/stage_e34_zl_protocol.sha256 (P10.4 list; summary)"
sha256sum -c reports/stage_e34_zl_protocol.sha256 2>&1 | awk '{print}' | sed 's/^/  /' | tail -20
echo "\$ sha256sum -c reports/stage_e33_pipeline_freeze.sha256 (E.33 freeze list; counts)"
sha256sum -c reports/stage_e33_pipeline_freeze.sha256 > "$SCR/e33freeze.out" 2>&1; echo "rc=$?"; grep -c ': OK$' "$SCR/e33freeze.out" | sed 's/$/ OK/'; grep -v ': OK$' "$SCR/e33freeze.out" | head -5
echo "\$ sha256sum reports/stage_e33_pipeline_freeze.sha256"; sha256sum reports/stage_e33_pipeline_freeze.sha256 | cut -d' ' -f1
for F in reports/stage_e36_zl_protocol_v1.1.sha256 reports/stage_e36_pipeline_freeze.sha256; do
  if [ -f "$F" ]; then echo "\$ cat $F; sha256sum"; cat "$F" | head -3; sha256sum "$F" | cut -d' ' -f1; fi
done
if [ -f reports/stage_e34_zl_protocol_v1.1.md ]; then echo "\$ sha256sum reports/stage_e34_zl_protocol_v1.1.md"; sha256sum reports/stage_e34_zl_protocol_v1.1.md; fi
echo "\$ free -m"; free -m | head -2
echo "\$ ls reports | grep -c stage_e36"; ls reports | grep -c stage_e36
