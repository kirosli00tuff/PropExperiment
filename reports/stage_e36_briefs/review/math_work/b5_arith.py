"""Section 2: P7.2 thresholds at N = 1038 from the formulas (own bisections) and from the P7.1
functions; P4.2's figures under 0.4's substitutions; the binomials; 1/sqrt(796); the plant
calibration arithmetic from ProofCoder_calibration.json. Nothing here reads E.36's code."""
import json
import math
import sys
from statistics import NormalDist

sys.path.insert(0, "/home/kiros-li/Documents/GitHub/PropExperiment")
sys.path.insert(0, "/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e32_briefs/protocol")
import numpy as np
import p7_final as P7  # the functions P7.1 names
import p7_thresholds as PT
from funnel.multiple_comparisons import deflated_sharpe_ratio, expected_max_sharpe

Z = NormalDist()
N, T_DISC, T_TEST = 1038, 796, 870
out = []
P = out.append

# ---- own formulas (Bailey & Lopez de Prado 2014) ----
G = 0.5772156649015329


def my_emax(n, var):
    return math.sqrt(var) * ((1 - G) * Z.inv_cdf(1 - 1 / n) + G * Z.inv_cdf(1 - 1 / (n * math.e)))


def my_dsr(sr, t, n, var, skew=0.0, kurt=3.0):
    sr0 = my_emax(n, var)
    return Z.cdf((sr - sr0) * math.sqrt(t - 1) / math.sqrt(1 - skew * sr + (kurt - 1) / 4 * sr * sr))


def bisect(f, lo=0.0, hi=1.0, it=200):
    for _ in range(it):
        mid = (lo + hi) / 2
        if f(mid):
            hi = mid
        else:
            lo = mid
    return hi


def my_se(sr, t):
    return math.sqrt((1 + sr * sr / 2) / (t - 1))


v_d, v_t = 1 / (T_DISC - 1), 1 / (T_TEST - 1)
sr0 = my_emax(N, v_d)
g3 = bisect(lambda s: my_dsr(s, T_DISC, N, v_d) >= 0.95)
t_bar = 3.0 / math.sqrt(T_TEST)
dsr_test = bisect(lambda s: my_dsr(s, T_TEST, N, v_t) >= 0.95)
b_test = max(t_bar, dsr_test)
g4 = bisect(lambda s: s - my_se(s, T_DISC) >= b_test)
sel = max(g3, g4)
sr80_test = b_test + Z.inv_cdf(0.8) * my_se(b_test, T_TEST)
sr80_exact = bisect(lambda s: Z.cdf((s - b_test) / my_se(s, T_TEST)) >= 0.8)
sr80_disc = sel + Z.inv_cdf(0.8) * my_se(sel, T_DISC)
P("## P7.2 at N = 1038 (T_disc 796, T_test 870), own bisections of the formulas")
P(f"- V_disc = 1/795 = {v_d:.9f}; V_test = 1/869 = {v_t:.9f}")
P(f"[quote removed: 20 words]")
P(f"[quote removed: 23 words]")
P(f"[quote removed: 23 words]")
P(f"[quote removed: 28 words]")
P(f"- binding selection threshold max(G3, G4) = {sel:.6f}")
P(f"[quote removed: 22 words]")
P(f"- SR80 discovery at the binding threshold = {sr80_disc:.6f} -> {sr80_disc:.4f} (protocol 0.2330)")
# e80 figures: e80 = SR80_test x sigma_h / sqrt(n) with sigma_h from 0.5 (20.37 / 28.10 / 38.21) and n = 17 / 8 / 4
for h, sig, n in ((15, 20.37, 17), (30, 28.10, 8), (60, 38.21, 4)):
    P(f"[quote removed: 22 words]")
for n in (1, 2, 4):
    P(f"[quote removed: 21 words]")
P(f"- 1/sqrt(796) = {1 / math.sqrt(796):.6f} (P4.2: 0.0354)")

P("\n## The same quantities from the P7.1 functions (p7_final, p7_thresholds, funnel.multiple_comparisons)")
f_sr0 = expected_max_sharpe(N, v_d)
f_g3 = PT.required_sharpe(N, T_DISC, v_d, 0.0, 3.0)
f_dsr_test = PT.required_sharpe(N, T_TEST, v_t, 0.0, 3.0)
f_b = max(3.0 / math.sqrt(T_TEST), f_dsr_test)
f_g4 = P7.g4_threshold(f_b, T_DISC)
f_s80 = f_b + Z.inv_cdf(0.8) * P7.se_sharpe(f_b, T_TEST)
P(f"- SR0 {f_sr0:.6f}; G3 {f_g3:.6f}; DSR_test {f_dsr_test:.6f}; b_test {f_b:.6f}; G4 {f_g4:.6f}; SR80_test {f_s80:.6f}")
P(f"[quote removed: 20 words]")
P(f"[quote removed: 17 words]")
P(f"- p7_final.report(200) lines naming the thresholds:")
for line in P7.report(200).splitlines():
    if any(k in line for k in ("SR0 =", "normal moments:", "b_test = max", "G4 threshold", "80%-power")):
        P("    " + line.strip())

P("\n## P4.2 figures under 0.4's substitutions")
# joint select-and-pass probability at a realised daily Sharpe s = 0.25 (same s in both windows)
for s in (0.25,):
    p_sel = 1 - Z.cdf((sel - s) / my_se(s, T_DISC))
    p_pass = Z.cdf((s - b_test) / my_se(s, T_TEST))
    P(f"[quote removed: 27 words]")
    pf_sel = 1 - Z.cdf((max(f_g3, f_g4) - s) / P7.se_sharpe(s, T_DISC))
    pf_pass = P7.power(s, f_b, T_TEST)
    P(f"  with the P7.1 functions: P(select) {pf_sel:.4f}, P(pass) {pf_pass:.4f}, product {pf_sel * pf_pass:.4f}")
# binomials
from math import comb
p14 = sum(comb(20, k) * 0.8**k * 0.2 ** (20 - k) for k in range(14, 21))
p2 = 1 - sum(comb(20, k) * 0.05**k * 0.95 ** (20 - k) for k in range(0, 2))
P(f"[quote removed: 25 words]")
P(f"[quote removed: 36 words]")

P("\n## Plant calibration (work/ProofCoder_calibration.json against synth36.calibrate)")
c = json.load(open("/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work/ProofCoder_calibration.json"))
steps = c["bisection"]
lo, hi = 0.1, 1.5
for mid, m, se in steps:
    assert abs(mid - 0.5 * (lo + hi)) < 1e-12, (mid, lo, hi)
    lo, hi = (mid, hi) if m < c["target"] else (lo, mid)
P(f"[quote removed: 22 words]"
  f"[quote removed: 18 words]")
vals = np.array(c["check_values"])
P(f"[quote removed: 23 words]")
P(f"[quote removed: 33 words]")
slope = (steps[-1][1] - steps[0][1]) / (steps[-1][0] - steps[0][0])
P(f"[quote removed: 31 words]")
P(f"[quote removed: 21 words]")
# drift moments at h = 15 for the plant AR(1) phi = 0.8187: g and vz (own formula)
phi = 0.8187307530779818
h = 15
cc = np.ones(h + 1)
cc[0], cc[h] = 59 / 60, 1 / 60
g = sum(cc[m] * phi**m for m in range(h + 1))
a = [sum(cc[m] * phi ** (m - k) for m in range(k, h + 1)) for k in range(1, h + 1)]
vz = (1 - phi * phi) * sum(x * x for x in a)
P(f"[quote removed: 44 words]"
  f"[quote removed: 23 words]")
P(f"- the generator's own check: phi^(1) {phi:.6f} = exp(-1/5) = {math.exp(-0.2):.6f}")
text = "\n".join(out) + "\n"
open("/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/review/math_work/b5_arith.md", "w").write(text)
print(text)
