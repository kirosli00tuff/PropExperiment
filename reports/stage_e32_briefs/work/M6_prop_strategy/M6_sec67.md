
## 6. Evidence table

Firm facts were not re-fetched; the decision is logged in pages/M6_prop_strategy/log.tsv. Firm pages read on
2026-10-20/21 (E.28) are 6 to 7 days old. The E.13 pages for Apex and Take Profit Trader were read on 2026-10-03,
24 days ago and so inside the 30-day line; Apex's text, however, is a 2026-03-03 Wayback capture. Lucid, Tradeify and
Bulenox forbid automated access (E.28's decisions), and the Apex and TPT terms were unreadable or forbid it (E.13), so
those pages could not have been re-fetched by automation anyway. All paths below are relative to reports/.

| Claim | Source (label) | Verbatim quote | Saved file | Status |
|---|---|---|---|---|
| TopstepX limit orders fill on trade-through | Topstep help centre, Order types, fills and slippage, dateModified 2026-09-16 (firm) | [quote removed: 21 words] | stage_e28_briefs/pages/A2_platforms/ts_8765442_fills.html.txt line 56 | as recorded by E.28 (fetched 2026-10-21) |
| Market orders on TopstepX | same page (firm) | [quote removed: 22 words] | same file, line 52 | as recorded by E.28 |
| Topstep bans queue farming, tight brackets, orders outside the BBO | Topstep, Prohibited Trading Strategies, lastUpdated 2026-06-10 (firm) | "Making hundreds of rapid trades to take advantage of preferential queue position in SIM" / "Using tight brackets or auto-breakeven to take advantage of favorable SIM fills" / "Placing orders at prices outside the current best bid or offer." / [quote removed: 16 words] | stage_e28_briefs/pages/A2_topstep/ts_10305426.html.txt lines 44, 52, 55, 57 | as recorded by E.28 (fetched 2026-10-21) |
| Topstep major-news rule | same page (firm) | "Purposefully trading your full Maximum Position Size directly into a scheduled major news event." | same file, line 46 | as recorded by E.28 |
| No automation on the Topstep LFA | Topstep help 10657969 (firm) | [quote removed: 28 words] | stage_e28_briefs/pages/A2_topstep/ts_10657969.html.txt line 135 | as recorded by E.28 |
| XFA is simulated with real payouts | Topstep help 8284215 (firm) | [quote removed: 17 words] | quoted in stage_e28_briefs/A2_firm_topstep.md line 60 (file ts_8284215.html.txt) | as recorded by E.28 |
| Rithmic paper trading fill rule | Rithmic account post on the Optimus Futures forum, 2019-01-31T11:25 UTC (forum: pointer only, quoting the vendor) | [quote removed: 57 words] / "our filling algorithmic treats each account separately" | stage_e28_briefs/pages/A2_platforms/optimus_rithmic_paper_2413.json (post 3) | pointer only; not a Rithmic document |
| Tradovate sim fills | Tradovate staff on the Tradovate community forum, 2021-05-21 (forum: pointer only) | "[quote removed: 34 words]" User (2021-05-14): "It takes price breaking through my limit in order to get filled" | stage_e28_briefs/pages/A2_platforms/tv_community_2279.json (posts 11, 2) | pointer only |
| Lucid routes | Lucid help, supported platforms, updated 2026-07-28 (firm) | [quote removed: 37 words] | quoted in stage_e28_briefs/A2_firm_lucid.md lines 223-226 (file sup_platforms2.html.txt) | as recorded by E.28 |
| Lucid sim fill rule unpublished | E.28 reader (negative evidence) | "[quote removed: 18 words]" | stage_e28_briefs/A2_firm_lucid.md line 228 | negative evidence |
| Lucid microscalping | Lucid help 11404742 (firm; Wayback 2026-03-30 and 2026-10-20 captures) | [quote removed: 16 words] | stage_e28_briefs/pages/A2_lucid/sup_microscalping_wb_20260330.html.txt line 20 | as recorded by E.28 |
| Lucid automation | Lucid general FAQ (firm; Wayback 2026-07-13) | [quote removed: 20 words] | quoted in stage_e28_briefs/A2_firm_lucid.md lines 179-181 (file lucid_general_faq_wb.html.txt) | as recorded by E.28 |
| Tradeify brokers | Tradeify platforms page (firm; Wayback 2026-10-13) | "Tradeify supports three broker connections: Tradovate, Rithmic, and WealthCharts. You select your broker at checkout." | quoted in stage_e28_briefs/A2_firm_tradeify.md lines 222-223 | as recorded by E.28 |
| Tradeify 10-second payout gate | Tradeify guidelines (firm; Wayback 2026-08-22) | [quote removed: 25 words] | stage_e28_briefs/pages/A2_tradeify/tf_guidelines_wb.html.body.txt lines 26-27 | as recorded by E.28 |
| Tradeify API live-only | E.28 reader (firm pages) | "[quote removed: 17 words]" | stage_e28_briefs/A2_firm_tradeify.md line 209 | as recorded by E.28 |
| MFFU sim-fill rules | MFFU fair-play article 8444599 (firm, 2026-08-24) | [quote removed: 73 words] | stage_e28_briefs/pages/A2_mffu/mffu_art_8444599.html.txt lines 24, 26, 18 | as recorded by E.28 |
| MFFU runs on Tradovate | E.28 reader | "Accounts are Tradovate accounts (login at trader.tradovate.com ...)" | stage_e28_briefs/A2_firm_mffu.md line 246 | as recorded by E.28 |
| Bulenox: Rithmic only; scalping algorithms banned | Bulenox terms (firm; Wayback 2026-10-19) and help (E.28) | [quote removed: 17 words] | stage_e28_briefs/A2_firm_bulenox.md lines 200-202 (TERMS lines 261-265) | as recorded by E.28 |
| Apex bans automation | Apex Prohibited Activities (firm; Wayback capture 2026-03-03, read by E.13 on 2026-10-03) | [quote removed: 28 words] | stage_e13_briefs/pages/PropVenues1/apex_wb_prohibited_old.txt lines 56-57 | as recorded by E.13; capture older than 30 days |
| Take Profit Trader bans all bots | TPT Universal Trading Policies (firm; updated 2026-06-12, read by E.13 on 2026-10-03) | [quote removed: 18 words] | stage_e13_briefs/pages/PropVenues1/tpt_utp.txt lines 8-9 | as recorded by E.13 |
| E.31 per-fill edges by fill model | E.31 return (program) | "[quote removed: 19 words]" | reports/E.31_RETURN.md line 191 | program result |
| E.29 micro payout thresholds | E.29 return (program) | "whose alone break-even is inflated by payout thresholds a one-lot micro rarely clears" | reports/E.29_RETURN.md section 1, line 16 | program result |
| V50 trade-through default | docs/DECISIONS.md V50 item 2 (program) | "Any later stage prices its fills under the trade-through rule unless a firm documents otherwise." | docs/DECISIONS.md lines 1038-1041 | program decision |
| Drawdown-time and drawdown-before-target formulas | Landriault, Li and Zhang (2014), arXiv 1403.1183v1 (academic) | eq. (2.7): "P {Mτa ≥ x} = ... = e^{−γx/(e^{γa} −1)}" (typography from pdftotext, cleaned) | pages/M6_prop_strategy/arxiv_1403.1183v1.txt line 230 | verified |
| Selection bias in limit vs market order cost | Peterson and Sirri (2002), JFQA, author copy (academic) | "We attribute the difference in costs to a selection bias" | pages/M6_prop_strategy/babson_limit_orders_jfqa2002.txt line 24 | verified |
| Fill probability vs waiting for a better price | Lehalle and Mounjid (2018), arXiv 1610.00261v4 (academic) | [quote removed: 21 words] | pages/M6_prop_strategy/arxiv_1610.00261v4.txt line 17 | verified |
| Penalty for unexecuted limit orders | Harris and Hasbrouck (1996), JFQA (academic) | none | none | [unverified: abstract via a search summary only] |
| Limit orders are price-contingent and adversely selected | Linnainmaa (2010), JF (academic) | none | none | [unverified: abstract via a search summary only] |

## 7. Planner pointers (reports/stage_e32_inputs/planner_research_prop_sim_fills.md): verification

| Planner pointer | Status | Evidence or reason |
|---|---|---|
| TopstepX help centre (2026-09-16): the market "has to trade through your price — not just touch it… Partial fills happen" | VERIFIED | ts_8765442_fills.html.txt line 56 (dateModified 2026-09-16T21:49:03Z), quote in section 6 |
| Combine and XFA simulated with real payouts; LFA live by call-up | PARTLY VERIFIED | XFA simulated with real payouts verified (ts_8284215 via A2_firm_topstep.md line 60). "Live by call-up only" not re-checked here [unverified] |
| API not allowed on the LFA: "automated strategies are not possible at this time in the Live Funded Account" | VERIFIED | ts_10657969.html.txt line 135 |
| Rithmic staff post on the Optimus Futures forum (2019-01-31) describing fills on trade-through and queue depletion; ambiguous whether joint or alternative; accounts simulated separately | VERIFIED as a pointer (forum post by the Rithmic account, not a Rithmic document) | optimus_rithmic_paper_2413.json post 3, 2019-01-31T11:25:18Z; the quote supports both readings, see (E3). Literally, "and" makes the conditions joint, which would be at least as strict as trade-through |
| Bulenox (Rithmic only; bots allowed if user-built), Tradeify and Lucid on their Rithmic routes | VERIFIED | A2_firm_bulenox.md line 200; A2_firm_tradeify.md lines 220-226; A2_firm_lucid.md lines 223-226 |
| Tradovate sim fill rule unpublished; staff say it "tries to mirror" exchange matching; users report trade-through-like behaviour | VERIFIED as a pointer | tv_community_2279.json posts 11 and 2 (forum). Negative evidence: no Tradovate document read states a sim fill rule |
| Tradovate used by MFFU and by the Tradovate routes at Tradeify, Take Profit Trader and Apex | PARTLY VERIFIED | MFFU and Tradeify verified (E.28). TPT lists Tradovate (tpt_platforms.txt line 22, E.13). Apex: only a page naming Tradovate for Canadian accounts (apex_wb_restricted.txt line 179); the full Apex route list is [unverified] |
| CQG sim fill rule unpublished; Lucid's CQG route uses it | PARTLY VERIFIED | The route is verified (Lucid platforms page). "Unpublished" rests on negative evidence: E.28 found no Lucid page with a fill rule, and no CQG document was read here |
| Market orders fill at the top of book in these sims; about half the spread per fill for one contract | PARTLY VERIFIED | TopstepX: "best fill available when your order hits the exchange" (line 52). No firm states a top-of-book sim rule for market orders; the half spread is E.28's convention, not a firm figure |
| Topstep bans queue farming in SIM, tight brackets and orders outside the BBO (2026-06-10); the last is ambiguous for resting limits deeper than the inside quote | VERIFIED | ts_10305426.html.txt (lastUpdated 2026-06-10T14:02:45Z), quotes in section 6. The ambiguity is real and also reaches stops and passive take-profits (5.3) |
| MFFU bans duplicate limit orders at one price and tight-bracket no-slippage farming | VERIFIED | mffu_art_8444599.html.txt lines 24, 26 |
| Lucid bans microscalping (more than 50% of profit from holds of 5 s or less) | VERIFIED | sup_microscalping_wb_20260330.html.txt line 20 (the E.31 notes had called this a secondary source; the firm page is on disk) |
| Tradeify gates funded payouts on holds over 10 s | VERIFIED | tf_guidelines_wb.html.body.txt lines 26-27: both conditions (over 50% of trades and over 50% of profit from holds over 10 s) |
| Apex bans automation entirely | VERIFIED as of a Wayback capture of 2026-03-03 | apex_wb_prohibited_old.txt lines 56-57. The capture is older than 30 days; the current terms were unreachable on 2026-10-03 (E.13), so it was not re-fetched |
| Take Profit Trader excludes automated seconds-scale systems | REFUTED as worded (the rule is broader) | tpt_utp.txt lines 8-9: "#1: No Trading Bots or Algos." covers every automated system, not only seconds-scale ones |
| A minutes-scale directional bot is outside all of these thresholds | PARTLY VERIFIED | It clears the numeric thresholds (Lucid 5 s, Tradeify 10 s) and Topstep's "seconds, not minutes" description. Apex and TPT ban bots outright, so there it is excluded whatever its horizon; Bulenox's "scalping" is undefined |
| Implication: market about -0.5; TT about -0.97 (about 0.5 worse than market); queue about -0.25 to -0.29 (0.2 to 0.25 better per fill, about 0.5 per round trip) | VERIFIED against E.31 | E.31_RETURN.md line 191. Arithmetic: 0.970 - 0.5 = 0.470; 0.5 - 0.287 = 0.213; 0.5 - 0.252 = 0.248; two legs 0.43 to 0.50 |
| These are unconditional per-fill figures; a directional strategy pays an opportunity cost on unfilled limits | VERIFIED (derivation and model) | Sections 2.2-2.3 (B3, B4) and 5.4: OC = 1.037 tick per signal at Topstep under TT, tau 1 min, in the stylised model |

## 8. Stopping rule and what was not done

- WebSearch calls in total: 2, both in the first spawn (Harris-Hasbrouck and Linnainmaa full texts; nothing free
  found). The re-spawn made no web calls. Every firm fact and planner pointer was checked against pages already saved
  by E.13, E.28 and E.31, which lie inside the 30-day line, except the Apex capture.
- Topics (a), (b) and (e) rest on three full-text academic sources plus derivations checked numerically. No new
  sources were sought on the firm topics, because the firm pages themselves are the evidence.
- Not done: no firm page re-fetched (all within 30 days, or barred by terms); Topstep's LFA "call-up" rule not
  re-checked; the CQG and WealthCharts fill rules are unknown (assumed TT, labelled); the funnel in sections 3 and 5
  is my simplification and not the program's prop_econ.
