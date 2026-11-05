import sys, json
sys.path.insert(0, "/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e36_briefs/work/pipeline")
import cal36, data36
d = cal36.trade_dates()[100]
a, _ = data36.load_zl(d)
n = len(a)
fl, ac, sd = a["flags"].tolist(), a["action"].tolist(), a["side"].tolist()
pr = a["price"].tolist(); bp, bs = a["bid_px_00"].tolist(), a["bid_sz_00"].tolist()
ap_, as_ = a["ask_px_00"].tolist(), a["ask_sz_00"].tolist()
cnt = dict(at=0, a=0, b=0, c=0, d=0, e=0)
prev_last = -1; start = 0
for i in range(n):
    if ac[i] == 84 and prev_last >= 0:
        # find batch end
        e = i
        while e < n and not (fl[e] & 128): e += 1
        if e < n:
            if sd[i] == 65 and pr[i] == bp[prev_last]: bid, p, sz = True, pr[i], bs[prev_last]
            elif sd[i] == 66 and pr[i] == ap_[prev_last]: bid, p, sz = False, pr[i], as_[prev_last]
            else: bid = None
            if bid is not None:
                cnt["at"] += 1
                found = None
                for k in range(start, e + 1):
                    px, s_ = (bp[k], bs[k]) if bid else (ap_[k], as_[k])
                    if px != p or s_ < sz: found = k; break
                if found is None: cnt["d"] += 1
                elif found < i: cnt["e"] += 1
                elif found == i: cnt["a"] += 1
                elif ac[found] in (67, 77): cnt["b"] += 1
                else: cnt["c"] += 1
    if fl[i] & 128: prev_last = i; start = i + 1
got = json.load(open(f"per_date/{d}.json"))["dc2"]
print(cnt)
print({k: got[v] for k, v in dict(at="t_at_touch", a="cat_a_on_T", b="cat_b_later_CM", c="cat_c_later_other", d="cat_d_later_batch", e="cat_e_pre_T").items()})
