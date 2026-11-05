"""[quote removed: 18 words]"""
import json
import math
import sys
from pathlib import Path
from statistics import NormalDist

W = Path("reports/stage_e36_briefs/work")
sys.path[:0] = [str(W / "pipeline"), "reports/stage_e32_briefs/protocol"]
import p7_final as p7  # noqa: E402
import search36 as s  # noqa: E402
import select36  # noqa: E402
from funnel.multiple_comparisons import deflated_sharpe_ratio, expected_max_sharpe  # noqa: E402
from p7_thresholds import required_sharpe  # noqa: E402
from screening import trial_registry as tr  # noqa: E402

ids = list(s.all_config_ids())
entry = tr.require_registered(ids, test="E36")
reg_ids = entry["test_ids"]
assert reg_ids == ids and len(set(reg_ids)) == 200, "registered ids differ from the P7.1 run order"
n = tr.current_n()
Z = NormalDist()
t_disc = p7.trade_dates(*p7.DISCOVERY) - p7.BURN_IN
t_test = p7.trade_dates(*p7.TEST_MBO) - p7.BURN_IN
assert (t_disc, t_test) == (796, 870)
v_d, v_t = 1 / (t_disc - 1), 1 / (t_test - 1)
sr0_d, sr0_t = expected_max_sharpe(n, v_d), expected_max_sharpe(n, v_t)
g3 = required_sharpe(n, t_disc, v_d, 0.0, 3.0)
t_bar = 3.0 / math.sqrt(t_test)
dsr_test = required_sharpe(n, t_test, v_t, 0.0, 3.0)
b_test = max(t_bar, dsr_test)
g4 = p7.g4_threshold(b_test, t_disc)
binding = max(g3, g4)
sr80_test = b_test + Z.inv_cdf(0.8) * p7.se_sharpe(b_test, t_test)
sr80_disc = binding + Z.inv_cdf(0.8) * p7.se_sharpe(binding, t_disc)
dsr_at_g3 = deflated_sharpe_ratio(g3, t_disc, n, v_d, 0.0, 3.0)["deflated_sharpe_ratio"]
dsr_at_b = deflated_sharpe_ratio(b_test, t_test, n, v_t, 0.0, 3.0)["deflated_sharpe_ratio"]
assert b_test == select36.b_test_at(n), "select36 and this script disagree on b_test"
table = {"G3": (g3, 0.1746, 4), "b_test": (b_test, 0.166967, 6), "G4": (g4, 0.2028, 4),
         "SR80_test": (sr80_test, 0.1957, 4), "SR80_disc": (sr80_disc, 0.2330, 4)}
out = {"entry_id": entry["entry_id"], "registered_ids": len(reg_ids), "n": n, "t_disc": t_disc, "t_test": t_test,
       "sr0_disc": sr0_d, "sr0_test": sr0_t, "g3": g3, "t_bar": t_bar, "dsr_test_sharpe": dsr_test, "b_test": b_test,
       "g4": g4, "binding": binding, "sr80_test": sr80_test, "sr80_disc": sr80_disc, "dsr_at_g3": dsr_at_g3,
       "dsr_at_b_test": dsr_at_b,
       "protocol_table_match": {k: round(v, d) == want for k, (v, want, d) in table.items()}}
(W / "c1/p7_2_at_N.json").write_text(json.dumps(out, indent=1) + "\n")
for k, v in out.items():
    print(k, repr(v))
sys.exit(0 if all(out["protocol_table_match"].values()) and n == 1038 else 1)
