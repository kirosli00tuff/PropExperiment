import json
E28='reports/stage_e28_briefs/A1_grains.json'; E28P='reports/stage_e28_briefs/pages/A1_grains/'
CORN=['ZC','XC','MZC']; SOY=['ZS','XK','MZS']; WHEAT=['ZW','XW','MZW']; OIL=['ZL','MZL']; MEAL=['ZM','MZM']
IDX={'ZC':0,'ZS':1,'ZW':2,'ZL':3,'ZM':4,'XC':5,'XK':6,'XW':7,'MZC':8,'MZS':9,'MZW':10,'MZL':11,'MZM':12}
def reuse(field, code, file=None):
    return {"file": file or E28, "field": f"[{IDX[code]}].{field} (candidate {code})"}
items=[
 dict(id="GRAINS-1",codes=["ZC"],topic="T1",field="median_spread_ticks",value=1.26,scope="product",
  window="2008-01-14..2010-01-29, last 40 trading days before the expiration month, day session (BBO)",
  detail="[quote removed: 19 words]",
  quote="[quote removed: 22 words]
  source=reuse('median_spread_ticks_main','ZC'),verified="reused"),
 dict(id="GRAINS-2",codes=["ZC","ZW","ZS"],topic="T1",field="median_spread_ticks",value=1.1,scope="product",
  window="nearby contracts, 2015-11-23..2016-03-31 (Arzandeh and Frank 2017/2019 AJAE)",
  detail="[quote removed: 19 words]",
  quote="0.27 cent (1.1 ticks) for grains",
  source=reuse('median_spread_ticks_main','ZW', ),verified="reused"),
 dict(id="GRAINS-3",codes=["ZS"],topic="T1",field="median_spread_ticks",value=1.118,scope="product",
  window="[quote removed: 20 words]",
  detail="[quote removed: 28 words]",
  quote="Bid-ask spread (cents per bushel) 0.2795 0.0063 0.2672 0.2945 0.3055 0.0115 0.2761 0.3402",
  source=reuse('median_spread_ticks_main','ZS'),verified="reused"),
 dict(id="GRAINS-4",codes=["ZC"],topic="T1",field="median_spread_ticks",value="about 1",scope="product",
  window="2008-01-14..2011-10-31, Globex, incl. USDA and index-roll days (Shang, Mallory, Garcia 2016)",
  detail="Quoted spread on USDA report and index-roll days averages near one tick.",
  quote="averaging very near to one 'tick' (0.25 cents)",
  source={"file":E28P+"agecon_285856.txt","field":"A1_grains.md F9 row ZC (reused)"},verified="reused"),
 dict(id="GRAINS-5",codes=["ZC"],topic="T1",field="touch_size",value={"bid_mean":377.69,"ask_mean":375.27},scope="product",
  window="nearby, 2015-11-23..2016-03-31",detail="[quote removed: 32 words]",
  quote="[quote removed: 17 words]",
  source=reuse('depth_best_level','ZC'),verified="reused"),
 dict(id="GRAINS-6",codes=["ZW"],topic="T1",field="touch_size",value={"bid_mean":45.26,"ask_mean":43.92},scope="product",
  window="nearby, 2015-11-23..2016-03-31",detail="MEAN contracts at best per side; not a median.",
  quote="[quote removed: 17 words]",
  source=reuse('depth_best_level','ZW'),verified="reused"),
 dict(id="GRAINS-7",codes=["ZS"],topic="T1",field="touch_size",value={"bid_mean":62.45,"ask_mean":64.0,"top_depth_bid_plus_ask_day_2019":103,"top_depth_bid_plus_ask_night_2019":43},scope="product",
  window="[quote removed: 16 words]",
  detail="Means, not medians. Peng's 'top depth' sums both sides; per side about 51 (day 2019).",
  quote="Top depth (number of contract) 103 32 45 212 43 10 24 83",
  source=reuse('depth_best_level','ZS'),verified="reused"),
 dict(id="GRAINS-8",codes=["MZC","MZS","MZW","MZL","MZM"],topic="T5",field="settlement_basis",value="financial, daily and final settlement to the standard-size contract's settlement price",scope="product",
  window="since launch 2025-02-24 (SER 9512)",detail="[quote removed: 24 words]",
  quote="Settlement Method Financially Settled; FAQ: [quote removed: 20 words]
  source=reuse('settlement','MZC'),verified="reused"),
 dict(id="GRAINS-9",codes=["XC","XK","XW"],topic="T5",field="settlement_basis",value="physical delivery (mini-sized certificates)",scope="product",
  window="CBOT rulebook chapters 10B, 11B, 14B",detail="Mini-sized corn, soybeans and wheat are physically delivered, not cash-settled off the full size.",
  quote="10B07. DELIVERIES BY MINI-SIZED ... CERTIFICATES AND DELIVERY",
  source=reuse('settlement','XC'),verified="reused"),
 dict(id="GRAINS-10",codes=["ZC","ZS","ZW","ZL","ZM"],topic="T5",field="settlement_basis",value="physical delivery",scope="product",
  window="CBOT rulebook chapters 10-14",detail="Full-size grains and oilseed products are physically delivered (shipping certificates / receipts).",
  quote="12107. REGISTRATION AND DELIVERY OF SOYBEAN OIL RECEIPTS AND DELIVERY",
  source=reuse('settlement','ZL'),verified="reused"),
 dict(id="GRAINS-11",codes=["ZC","ZS","ZW","XC","XK","XW","MZC","MZS","MZW"],topic="T2b",field="mm_program",value="[quote removed: 17 words]",scope="product",
  window="checked 2026-10-21 (E.28); 2026-10-01 fee schedule",detail="[quote removed: 22 words]",
  quote="Fee Waiver table lists only \"Hard Red Spring Wheat Futures (HRS) & Options (HSO)\", \"Spot-Quoted Futures - Dow Jones (QDF)\", \"Rapeseed Oil Futures (RSO)\"",
  source=reuse('market_maker_program','ZC'),verified="reused"),
 dict(id="GRAINS-12",codes=["ZL","ZM","MZL","MZM"],topic="T2b",field="mm_program",value="none in force 2021-2026 found; historical ETH fee incentive 2011 covered ZL and ZM",scope="product",
  window="checked 2026-10-21 (E.28)",detail="Not proof that none exists.",
  quote="Fee Waiver table lists only \"Hard Red Spring Wheat Futures (HRS) & Options (HSO)\", \"Spot-Quoted Futures - Dow Jones (QDF)\", \"Rapeseed Oil Futures (RSO)\"",
  source=reuse('market_maker_program','ZL'),verified="reused"),
 dict(id="GRAINS-13",codes=["XC","XK","XW"],topic="T2b",field="mm_program",value="mini-sized grains MM program 2007-11-01..2009-12-31 (expired); none 2021-2026 found",scope="product",
  window="2007-11-01..2009-12-31",detail="[quote removed: 16 words]",
  quote="Start Date is November 1, 2007 End Date is December 31, 2009",
  source=reuse('market_maker_program','XC'),verified="reused"),
 dict(id="GRAINS-14",codes=["MZC","MZS","MZW","MZL","MZM","XC","XK","XW","ZC","ZS","ZW","ZL","ZM"],topic="T7",field="session_handoff",value="Globex Sun-Fri 19:00-07:45 CT and Mon-Fri 08:30-13:20 CT",scope="product",
  window="current (2025 SER; same for all grain classes)",detail="[quote removed: 38 words]",
  quote="[quote removed: 21 words]
  source=reuse('trading_hours','ZC'),verified="reused"),
]
with open('reports/stage_e32b_briefs/work/GRAINS/GRAINS_items.jsonl','a') as fh:
    for it in items: fh.write(json.dumps(it,ensure_ascii=False)+'\n')
print(len(items))
