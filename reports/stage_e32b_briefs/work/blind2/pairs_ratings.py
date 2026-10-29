import json
d = json.load(open('/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e32b_briefs/F4_masked_firms.json'))
P = d['pairs']
def ids(p, *whats):
    out = [it['id'] for it in p['R_facts'] if any(w in it['what'] for w in whats)]
    return ' '.join('[%s]' % i for i in out)
A = {
 'V-FRQI': (3, "[quote removed: 77 words]"),
 'V-PCDG': (2, "[quote removed: 41 words]"),
 'V-PCAN': (2, "[quote removed: 40 words]"),
 'V-CXFO': (2, "[quote removed: 39 words]"),
 'V-OJVP': (2, "[quote removed: 49 words]"),
}
FRQI_NEWS_BLOCK = {'K-FICQ', 'K-QAJV', 'K-KVJD', 'K-LGJM'}
FRQI_NEWS_CAP = {'K-RISF', 'K-DNXQ', 'K-YEPF', 'K-NYZZ', 'K-OEVC', 'K-SLBV'}
CRYPTO_LISTED_FLAG = {'K-UQNU', 'K-ZXJD', 'K-JGJF', 'K-OJGY'}
CXFO_RESTRICTED = {'K-AAUT', 'K-YBWI', 'K-YJXE', 'K-DLUC'}
out = {}; alts = {}
for pk, p in P.items():
    f, c = pk.split('|')
    listed = p['listed_on_modelled_plan']
    rid = ids(p, 'restrictions recorded', 'news window', 'product cap', 'trading hours')
    if not listed:
        alt = 4
        extra = ''
        if f == 'V-FRQI' and c in ('K-AAUT', 'K-YBWI'):
            alt = 1; extra = '; 50K volatility cap 0 contracts'
        if f == 'V-CXFO' and c in CXFO_RESTRICTED:
            alt = 1; extra = '; product restricted from trading (temporary, since 2026-02-07)'
        R = (1, "[quote removed: 19 words]" % (extra, rid))
        alts[pk] = ('R', alt, 'if listing is treated as a separate gate, the stated restrictions alone give %d' % alt)
    elif f == 'V-FRQI' and c in FRQI_NEWS_BLOCK:
        R = (3, "[quote removed: 38 words]" % rid)
        alts[pk] = ('R', 2, 'a week holding CPI, PPI and an FOMC decision and press conference has more than 2 windows')
    elif f == 'V-FRQI' and c in FRQI_NEWS_CAP:
        R = (4, "[quote removed: 31 words]" % rid)
        alts[pk] = ('R', 3, 'if the Tier 1 size cap counts as a restriction around <=2 scheduled events a week')
    elif f == 'V-CXFO':
        R = (4, "[quote removed: 32 words]" % rid)
        if c in ('K-SGKW', 'K-PXYN', 'K-LRVK'):
            alts[pk] = ('R', 1, 'conflicting page lines ("no open positions or orders 2 minutes before and after any data release"; Tier 1 trading "restricted"): with EIA weekly plus Tier 1 macro this combines the 2 and 3 cases')
        elif c in ('K-OQCY', 'K-IXHJ', 'K-AJZH', 'K-ODAS', 'K-KQRO'):
            alts[pk] = ('R', 1, 'conflicting page lines: agricultural reports (weekly in season) plus Tier 1 macro would combine the 2 and 3 cases')
        else:
            alts[pk] = ('R', 3, 'conflicting page lines ("no open positions or orders 2 minutes before and after any data release"): Tier 1 macro windows only')
    else:
        R = (4, "[quote removed: 21 words]" % rid)
        if f == 'V-FRQI':
            R = (4, "[quote removed: 23 words]" % rid)
    if listed and c in CRYPTO_LISTED_FLAG and pk not in alts:
        alts[pk] = ('R', 1, "[quote removed: 25 words]")
    a = A[f]
    out[pk] = {'R': {'value': R[0], 'unknown': False, 'reason': R[1]}, 'A': {'value': a[0], 'unknown': False, 'reason': a[1]}}
assert len(out) == 235
json.dump(out, open('/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e32b_briefs/work/blind2/r_pairs.json', 'w'), indent=1)
json.dump(alts, open('/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e32b_briefs/work/blind2/r_pairs_alts.json', 'w'), indent=1)
import collections
print('pairs', len(out), 'R values', collections.Counter(v['R']['value'] for v in out.values()), 'A values', collections.Counter(v['A']['value'] for v in out.values()), 'alts', len(alts))
