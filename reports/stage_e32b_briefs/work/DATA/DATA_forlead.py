import json
P='/home/kiros-li/Documents/GitHub/PropExperiment/reports/stage_e32b_briefs/F2_data_access.json'
d=json.load(open(P)); C=d['codes']; R=d['ratios']
band=lambda k: 0 if k<=10 else (1 if k<=50 else 2)
r=R['r']; zm=R['zm_comparison']['ratio_zm_mbo_over_mbp1']
est=[c for c,v in C.items() if v['k_method'].startswith('scaled') and v['k_usd_month'] is not None and 'mbp1_sample_days' in v['k_inputs']]
shift=[]
for c in est:
    k=C[c]['k_usd_month']; b=C[c]['k']; k2=k/r*zm; k3=k/r
    shift.append((c,round(k,2),b,round(k3,2),band(k3),round(k2,1),band(k2)))
bandchg_zm=[(c,b,b2) for c,k,b,k3,b3,k2,b2 in shift if b2!=b]
bandchg_1=[(c,b,b3) for c,k,b,k3,b3,k2,b2 in shift if b3!=b]
d['ratios']['k_band_under_alternative_r']={'r_1.0':[{'code':c,'band':b,'band_alt':b3} for c,b,b3 in bandchg_1],
 'r_zm_comparison_%.3f'%zm:[{'code':c,'band':b,'band_alt':b2} for c,b,b2 in bandchg_zm],
 'note':'codes whose k band (0: <=10, 1: <=50, 2: >50) changes if r were 1.0 or the ZM comparison ratio instead of the ES-proxy r; day-sample codes only'}
unk=[c for c,v in C.items() if v['k_method']=='unknown']
pdiff=[c for c,v in C.items() if v['p_spec_reading']!=v['p']]
vac=[c for c,v in C.items() if v['p_vacuous_short_history']]
fl=[]
fl.append({'id':'FL-1','topic':'k: sample days vs months','facts':"[quote removed: 125 words]",'decision_needed':'confirm 21 trading days per month (or choose another scale)'})
fl.append({'id':'FL-2','topic':'r cannot be computed as written','facts':"[quote removed: 101 words]"%(r,R['r_alt_mbp10'],R['r_month_alt'],zm,R['zm_comparison']['zs_zl_monthly_mbp1_same_months']['ZS.v.0']['same_month_ratio_zm_mbo_over_this_mbp1'],R['zm_comparison']['zs_zl_monthly_mbp1_same_months']['ZL.v.0']['same_month_ratio_zm_mbo_over_this_mbp1'],len(bandchg_zm),len(est),[c for c,_,_ in bandchg_zm]),'decision_needed':'accept the ES proxy for r, or name another r'})
fl.append({'id':'FL-3','topic':'ZM ledger MBO covers two contracts','facts':'ZM k (1.671 USD/month, ledger MBO) is the mean of 40 whole-month quotes for ZM.v.0,ZM.v.1 together (2020-11..2024-02); a front-only month is lower. Band 0 either way.'})
fl.append({'id':'FL-4','topic':'k unknown (rule step 4)','facts':'No ledger MBO, mbp-1 or tbbo quote for: '+', '.join(unk)+' (%d codes). k = unknown, band 1 under spec D5.'%len(unk)})
fl.append({'id':'FL-5','topic':'published Databento price','facts':'No numeric $/GB for GLBX.MDP3 MBO could be retrieved: the pricing page renders its rate table client-side (Scrapling-rendered copy saved), the FAQ gives only the basis ($/GB of uncompressed size). The "$0.50/GB" figure is a search snippet, [unverified], unused.'})
fl.append({'id':'FL-6','topic':'h evidence for listing dates','facts':'E.28 A1 has no listing date for GC, SI, HG, YM, 6E, 6A, ZT, ZF, ZN and the CBOT grains. For all but SI, evidence that the product traded by 2010-07 (vendor ohlcv-1m file names from 2010, or stage_e16_windows start_month 2010-07 with e12_quoted_usd > 0) puts the MBO start at 2017-05-21 (h = 0). SI has no such evidence (vendor files 2025-04 on; not in the 27 E.16 markets): h = 1 (unknown). XC, XK, XW are scored from E.28 listing 2003/2007 but whether Databento GLBX.MDP3 carries them was not verifiable without the API. Databento states MBO granularity only from 2017-05-21 for the whole dataset (no per-product MBO dates published).','decision_needed':'accept SI h = 1 (unknown) or supply a listing source'})
fl.append({'id':'FL-7','topic':'p: holdout-2 seal after 2024-03','facts':"[quote removed: 77 words]"%', '.join(pdiff),'decision_needed':'choose the reading'})
fl.append({'id':'FL-8','topic':'p: vacuous 1 on short history','facts':'p = 1 only because the underlying has under 36 months of history before 2024-03-01 (so no 36-month stretch exists), although no registered search read it: %s (listed 2021-08-16, 30.5 months). Borderline other way: ETH and MET (ETH listed 2021-02-08, 36.7 months, unread) get p = 0; MBT and BTC (BTC listed 2017-12-18) p = 0.'%', '.join(vac),'decision_needed':'keep the mechanical value or override'})
fl.append({'id':'FL-9','topic':'p: what counts as a read','facts':"[quote removed: 125 words]",'decision_needed':'confirm which registrations count as reads'})
fl.append({'id':'FL-10','topic':'o borderline','facts':'MBT owned ohlcv-1m covers about 33.9 months before 2024-03-01 (listing 2021-05-03), under 36; o = 1 for MBT/BTC (no sibling data). SI and SIL, MET, ETH, rates yields, MNQ siblings: see o_inputs. MNQ gets o = 0 through its sibling NQ.'})
fl.append({'id':'FL-11','topic':'spent windows (reported, not scored)','facts':'docs/DECISIONS.md:773-777: E22-F1 spends holdout 2 for MGC, MCL and MNG on daily prices (trend-type and multi-day hypotheses only). E.33 spent ZM MBO and ZS/ZL MBP-1 2020-12..2024-02 (discovery). The soy test window 2017-05-01..2020-11-30 stays sealed (E.33c_RETURN.md:32,344). holdout status unlocks_logged 0 at start and end.'})
d['for_lead']=fl
json.dump(d,open(P,'w'),indent=1)
print(len(fl), len(unk), pdiff, vac, bandchg_zm)
