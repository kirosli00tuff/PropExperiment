# Stage E.19 Task 1: Topstep rules and fees, 50K / 100K / 150K Combine and XFA (sourced)

Worker: TopstepRules-OpusHigh (opus, high). Generated 2026-10-10T17:23:08-07:00 (PDT). Status: FINAL. Machine-readable twin: reports/stage_e19_rules.json (schema e19-rules-1, 214 rules, 42 practices). Fetch log with UTC and PDT times, HTTP status and sha256: reports/stage_e19_briefs/rules_fetch_log.md. Raw pages and stripped text: reports/stage_e19_briefs/pages/.

Rule status counts: SOURCED 198, INFERRED 6, UNSOURCED 7, CONFLICT 3. Validation (scratch script, counts only): JSON loads; all 214 leaves of `global` and `sizes` have exactly one RULE; value = readings[0] for every rule; every SOURCED / INFERRED / CONFLICT quote and every practice quote is found verbatim in its source's .txt after collapsing whitespace runs to one space (table cells are joined by ' | ' in the stripped text). 24 scaling-plan rules (source S40) are checked against the worker's transcription of the image, not against page text.

Method: curl with a browser User-Agent, one request per page, at least 3.5 s apart. All 41 requests returned HTTP 200, so no fallback (WebFetch, scrapling, Firecrawl) was used. No WebSearch was used, so no budget notice arose.

## 1. Sources

| S-id | URL | Title | Page updated | Fetched (PDT) | Method | sha256 (first 12) |
|---|---|---|---|---|---|---|
| S01 | https://www.topstep.com/robots.txt | www.topstep.com robots.txt | not shown | 2026-10-10 17:09:43 PDT | curl (200) | 8db9cabbe212 |
| S02 | https://help.topstep.com/robots.txt | help.topstep.com robots.txt | not shown | 2026-10-10 17:09:47 PDT | curl (200) | 47f8552e0c17 |
| S03 | https://www.topstep.com/sitemap.xml | www.topstep.com sitemap.xml | not shown | 2026-10-10 17:09:55 PDT | curl (200) | 7b4b27e0bd20 |
| S04 | https://www.topstep.com/terms-of-use | Topstep Terms of Use | Last updated: September 21, 2026 | 2026-10-10 17:10:05 PDT | curl (200) | 22aae4b54233 |
| S05 | https://help.topstep.com/sitemap.xml | help.topstep.com sitemap.xml | not shown | 2026-10-10 17:10:34 PDT | curl (200) | 7b381bb653bc |
| S06 | https://help.topstep.com/en/articles/14289835-topstep-pricing-and-payment-questions | Topstep Pricing and Payment Questions | dateModified 2026-09-25T22:00:42Z | 2026-10-10 17:10:48 PDT | curl (200) | b258d8f134ec |
| S07 | https://help.topstep.com/en/articles/8284197-trading-combine-parameters | Trading Combine Parameters | dateModified 2026-09-24T20:21:06Z | 2026-10-10 17:10:52 PDT | curl (200) | b561e7ba378c |
| S08 | https://help.topstep.com/en/articles/8284121-trading-combine-subscriptions | Trading Combine Subscriptions | dateModified 2026-09-04T12:58:40Z | 2026-10-10 17:10:56 PDT | curl (200) | 8d4b175dd245 |
| S09 | https://help.topstep.com/en/articles/8284128-what-is-a-reset | What is a Reset? | dateModified 2026-09-25T22:00:43Z | 2026-10-10 17:11:00 PDT | curl (200) | 39ee8dbc22dd |
| S10 | https://help.topstep.com/en/articles/10370307-reset-purchase-limits | Reset Purchase Limits | dateModified 2026-06-18T19:50:44Z | 2026-10-10 17:11:04 PDT | curl (200) | 32f5ba67902c |
| S11 | https://help.topstep.com/en/articles/8284204-what-is-the-maximum-loss-limit | What is the Maximum Loss Limit? | dateModified 2026-09-18T18:51:37Z | 2026-10-10 17:11:09 PDT | curl (200) | 02094fba651a |
| S12 | https://help.topstep.com/en/articles/10490293-daily-loss-limit-in-the-trading-combine-and-express-funded-account | Daily Loss Limit in the Trading Combine and Express Funded Account | dateModified 2026-06-30T17:30:14Z | 2026-10-10 17:11:13 PDT | curl (200) | 0be1d2bdfe00 |
| S13 | https://help.topstep.com/en/articles/8284208-consistency-at-topstep | Consistency at Topstep | dateModified 2026-09-17T14:21:11Z | 2026-10-10 17:11:17 PDT | curl (200) | 120dad696e14 |
| S14 | https://help.topstep.com/en/articles/8284215-express-funded-account-parameters | Express Funded Account Parameters | dateModified 2026-08-05T19:49:02Z | 2026-10-10 17:11:21 PDT | curl (200) | 6cad53f60774 |
| S15 | https://help.topstep.com/en/articles/8284217-express-funded-account-activation | Express Funded Account Activation | dateModified 2026-09-24T20:17:59Z | 2026-10-10 17:11:25 PDT | curl (200) | a72d1db675a1 |
| S16 | https://help.topstep.com/en/articles/8284223-what-is-the-scaling-plan | What is the Scaling Plan? | dateModified 2026-07-16T14:03:03Z | 2026-10-10 17:11:29 PDT | curl (200) | 172d04704e39 |
| S17 | https://help.topstep.com/en/articles/8284233-topstep-payout-policy | Topstep Payout Policy | dateModified 2026-09-30T20:32:23Z | 2026-10-10 17:11:34 PDT | curl (200) | 03f6730727e2 |
| S18 | https://help.topstep.com/en/articles/12060405-back2funded-rules-guidelines-and-how-it-works | Back2Funded: Rules, Guidelines, and How It Works | dateModified 2026-09-29T20:43:51Z | 2026-10-10 17:11:38 PDT | curl (200) | 45206bf407c4 |
| S19 | https://help.topstep.com/en/articles/13747178-live-funded-account-call-up-and-call-down-process | Live Funded Account Call Up and Call Down Process | dateModified 2026-09-29T20:44:55Z | 2026-10-10 17:11:42 PDT | curl (200) | b214731489dd |
| S20 | https://help.topstep.com/en/articles/10657969-live-funded-account-parameters | Live Funded Account Parameters | dateModified 2026-10-01T20:23:30Z | 2026-10-10 17:11:46 PDT | curl (200) | b704936434cc |
| S21 | https://help.topstep.com/en/articles/13747047-understanding-hedging | Understanding Hedging | dateModified 2026-07-27T16:46:41Z | 2026-10-10 17:11:50 PDT | curl (200) | 431aa43eb973 |
| S22 | https://help.topstep.com/en/articles/8284211-economic-releases | Economic Releases | dateModified 2026-09-10T15:42:23Z | 2026-10-10 17:11:54 PDT | curl (200) | ca8e1831bb05 |
| S23 | https://help.topstep.com/en/articles/10305426-prohibited-trading-strategies-at-topstep | Prohibited Trading Strategies at Topstep | dateModified 2026-06-10T14:02:45Z | 2026-10-10 17:11:59 PDT | curl (200) | f96ffdc0ea4d |
| S24 | https://help.topstep.com/en/articles/10296582-prohibited-conduct | Prohibited Conduct | dateModified 2026-09-30T21:58:14Z | 2026-10-10 17:12:03 PDT | curl (200) | 282c8dad905a |
| S25 | https://help.topstep.com/en/articles/10290170-professional-behavior-at-topstep | Professional Behavior at Topstep | dateModified 2026-06-10T14:21:59Z | 2026-10-10 17:12:07 PDT | curl (200) | 59591a1077a8 |
| S26 | https://help.topstep.com/en/articles/11187768-topstepx-api-access | TopstepX API Access | dateModified 2026-09-17T14:57:17Z | 2026-10-10 17:12:11 PDT | curl (200) | decebc97ca35 |
| S27 | https://help.topstep.com/en/articles/8765442-order-types-fills-and-slippage | Order Types, Fills, and Slippage | dateModified 2026-09-16T21:49:03Z | 2026-10-10 17:12:15 PDT | curl (200) | 407bcde4c41c |
| S28 | https://help.topstep.com/en/articles/8284229-what-are-the-costs-in-the-live-funded-account | What are the costs in the Live Funded Account? | dateModified 2026-06-16T19:13:01Z | 2026-10-10 17:12:24 PDT | curl (200) | 6e0758bfd452 |
| S29 | https://help.topstep.com/en/articles/8284099-topstep-program-overview | Topstep Program Overview | dateModified 2026-09-10T14:13:47Z | 2026-10-10 17:12:28 PDT | curl (200) | a2973a148a5f |
| S30 | https://help.topstep.com/en/articles/10406542-what-is-responsible-trading | What is Responsible Trading? | dateModified 2026-08-13T14:00:22Z | 2026-10-10 17:12:32 PDT | curl (200) | ca9a4a0909ac |
| S31 | https://help.topstep.com/en/articles/13620045-what-is-the-responsible-trading-program | What is the Responsible Trading Program? | dateModified 2026-10-01T20:20:03Z | 2026-10-10 17:12:36 PDT | curl (200) | 44452f96ffb1 |
| S32 | https://help.topstep.com/en/articles/13613539-risk-adjustments-high-risk-high-volatility | Risk Adjustments: High Risk/High Volatility | dateModified 2026-10-08T14:00:44Z | 2026-10-10 17:12:41 PDT | curl (200) | 1dc851d1475d |
| S33 | https://help.topstep.com/en/articles/8284117-topstep-refund-policies | Topstep Refund Policies | dateModified 2026-10-01T21:35:47Z | 2026-10-10 17:12:45 PDT | curl (200) | ab30af26594f |
| S34 | https://help.topstep.com/en/articles/10551016-what-is-the-focused-trader-program | What is the Focused Trader Program? | dateModified 2026-08-10T19:08:09Z | 2026-10-10 17:12:49 PDT | curl (200) | 3619cc91b7a6 |
| S35 | https://www.topstep.com/express-funded-account-rules | Topstep Express Funded Account Rules (www) | Last updated: June 26, 2025 | 2026-10-10 17:12:53 PDT | curl (200) | e4ab3d9923a6 |
| S36 | https://www.topstep.com/live-funded-account-rules | Live Funded Account Rules (www) | Last updated: July 1, 2026 | 2026-10-10 17:12:57 PDT | curl (200) | 96bfd49970f8 |
| S37 | https://www.topstep.com/double-payout-caps-terms-conditions | Double Payout Caps Terms & Conditions (www) | not shown | 2026-10-10 17:13:01 PDT | curl (200) | 7121a2dd37da |
| S38 | https://www.topstep.com/no-activation-fee | No Activation Fee. Trade Your Way (www) | not shown | 2026-10-10 17:13:04 PDT | curl (200) | 3553d84ef140 |
| S39 | https://www.topstep.com/responsible-trading | Responsible trading (www) | not shown | 2026-10-10 17:13:08 PDT | curl (200) | 35d070c006d2 |
| S40 | https://downloads.intercomcdn.com/i/o/bjnr216i/2431115610/e9b4f24c46bea0fcd5c4e3d008d7/19155321446035?<signed query string in log> | Scaling Plan image 'XFA charts - hc.png' (in 8284223) | image in 8284223 (page dateModified 2026-07-16T14:03:03Z); identical sha256 to E.12 copy | 2026-10-10 17:14:27 PDT | curl (200) | 55ec76b4b293 |
| S41 | https://help.topstep.com/en/articles/14434175-topstepx | TopstepX (Trade Copier section) | dateModified 2026-09-25T22:00:44Z | 2026-10-10 17:16:24 PDT | curl (200) | 9f4cc4500051 |

Help-centre 'page updated' is the article's JSON-LD dateModified (UTC); www pages show their own 'Last updated' text where present.

## 2. Terms check (verbatim)

- robots.txt: www.topstep.com (S01): 'User-agent: * / Disallow: /api / Disallow: /design-pages' (help pages, terms and rules pages not disallowed). help.topstep.com (S02): 'User-agent: * / Disallow: /not-authorized / Disallow: /not-found / Disallow: /[helpCenterIdentifier]/ / Crawl-delay: 1' (/en/articles/ not disallowed; crawl delay 1 s).
- Automated-access clause (S04): Terms of Use (S04, 'Last updated: September 21, 2026'), section [quote removed: 63 words] Also in section 28: [quote removed: 40 words] No clause on bots, scraping or automated access in general was found (grep for automat|scrap|robot|crawl|spider|bots|data mining|harvest).
- Decision: Proceeded with targeted fetches; judgment flagged for the lead. The Terms ban crawling/spidering (systematic link-following traversal, by manual or automated means), not automated access as such, and both robots.txt files permit the article paths (help centre Crawl-delay 1). This task made 41 requests (40 public pages, of which 2 robots.txt and 2 sitemaps, plus 1 image), one request each, at least 3.5 s apart, by curl with a browser User-Agent, with no link-following beyond reading two sitemaps once to find article URLs; that was treated as retrieval rather than crawling. No login, no account, no API, no scrapling stealthy-fetch (the Terms do not expressly allow automated access), no Firecrawl. Order of events: robots.txt (both), the www sitemap (to locate the Terms) and the Terms were fetched first; all rule pages after the clause was read. If the lead reads section 28 as forbidding this, every quote here can be traced to the E.12 raw pages (reports/stage_e12_briefs/topstep_pages/, 9 articles fetched 2026-10-03) or must be marked UNSOURCED.

## 3. Rule table

Size is the size block (`global` for account-wide rules). Quotes are cut to 40 words; the JSON holds them in full.

| ID | Size | Rule (path) | Value | Status | Source | Quote | Note |
|---|---|---|---|---|---|---|---|
| R001 | global | max_active_xfas | 5 | SOURCED | S14 | You can hold up to 5 active XFAs at a time. | S35: '5 active or pending XFAs'. Pass at the limit: XFA goes on hold (global.pass_at_xfa_limit). FTP: 1; Shoulder Tap: 1. |
| R002 | global | profit_split_trader | 0.9 | SOURCED | S17 | 90/10 profit split — you keep 90% | Legacy exception (traders who joined the new dashboard before Jan 12, 2026: 100% of first $10,000) does not apply to new accounts. |
| R003 | global | billing_period_calendar_days | 30 | SOURCED | S08 | It Rebills every 30 days from your original sign-up date. |  |
| R004 | global | rebill_adds_reset_credit | true | SOURCED | S09 | Every monthly Rebill adds 1 Reset Credit to your Reset Bank. | Credit is tied to size AND type; credits issued on/after 12/11/2025 expire 1 year after added. |
| R005 | global | reset_pushes_rebill | true | SOURCED | S09 | Resetting your account pushes your Rebill date out 30 days from the date of purchase. | Applies to Reset Credits too. |
| R006 | global | resets_per_day | 2 | SOURCED | S10 | 2 Resets per account per calendar day | S09: '2 Resets per account each day.' |
| R007 | global | combine_time_limit_days | null | SOURCED | S08 | No time limit for passing. |  |
| R008 | global | payout_min_request_usd | 125.0 | SOURCED | S17 | Minimum Payout: $125 |  |
| R009 | global | payout_day_counts_toward_next_window | false | SOURCED | S17 | The trading day your Payout is requested doesn't count toward your next 5. | Consistency path: 'The trading day your Payout is requested doesn't count toward your next 3.' A request after 5:00 PM CT belongs to the next trading day. |
| R010 | global | xfa_inactivity_close_days | 30 | SOURCED | S14 | XFAs with no trading activity for more than 30 days may be closed. | 'may be closed' (discretionary). 'XFAs can't be put on hold.' |
| R011 | global | callup.type | discretionary | SOURCED | S19 | [quote removed: 30 words] | Factors listed: consistency, risk management, position sizing, products, stops, previous call-ups, payout history, overall behavior. www stats (S37 footer): 0.71% of XFA participants were called up in 2025. |
| R012 | global | callup.n | null | SOURCED | S19 | [quote removed: 21 words] |  |
| R013 | global | callup.usd | null | SOURCED | S19 | [quote removed: 21 words] | No dollar trigger published. |
| R014 | global | callup.closes_all_xfas | true | SOURCED | S20 | When the call-up comes, all Express Funded Accounts (XFA) close. | S20 FAQ: 'When you receive a Live Funded Account, all Express Funded Accounts are closed.' |
| R015 | global | callup.xfa_balance_on_callup | transferred_to_lfa_capped: sum of eligible XFA balances, capped at the LFA size, excess forfeited; 20% tradable (min $10,000 from the capped amount), 80% reserve released in 4 x 25% at the Combine profit target per unlock | SOURCED | S19 | [quote removed: 25 words] | S20: LFA size = average funded tier of active eligible XFAs with >=1 payout (all XFAs if none paid), rounded UP to 50K/100K/150K; [quote removed: 25 words] What happens when the capped amount is below $10,000 is not stated. |
| R016 | global | callup.can_decline | false | SOURCED | S20 | [quote removed: 35 words] | ADDED FIELD. |
| R017 | global | callup.start_tradable_frac | 0.2 | SOURCED | S20 | 20% available to trade immediately — minimum $10,000 | ADDED FIELD. |
| R018 | global | callup.min_tradable_usd | 10000.0 | SOURCED | S20 | 20% available to trade immediately — minimum $10,000 | ADDED FIELD. |
| R019 | global | callup.reserve_increments | 4 | SOURCED | S20 | 80% held in Reserve — released in 4 increments of 25% as you hit profit thresholds | ADDED FIELD. Unlock target per increment = Combine profit target (3,000 / 6,000 / 9,000); reviewed weekly; net profit since last expansion. |
| R020 | global | callup.lfa_api_allowed | false | SOURCED | S20 | [quote removed: 28 words] | ADDED FIELD. S26 agrees: 'No, Live funded accounts are not allowed to trade through the ProjectX API.' |
| R021 | global | callup.lfa_trade_copier_allowed | false | SOURCED | S41 | Live Funded Account® accounts cannot use the Trade Copier. | ADDED FIELD. |
| R022 | global | callup.lfa_close_below_usd | 1000.0 | SOURCED | S20 | [quote removed: 24 words] | ADDED FIELD. Remaining balance is paid as a final payout; unlocked reserve forfeited. |
| R023 | global | callup.combine_activation_blocked_while_lfa | true | SOURCED | S20 | [quote removed: 19 words] | ADDED FIELD. |
| R024 | global | dll_doubles_payout_caps | true | SOURCED | S17 | [quote removed: 24 words] | Offer still live at fetch: S37 [quote removed: 31 words] |
| R025 | global | dll_cap_requires_dll_at_combine_purchase | true | CONFLICT | S17 | [quote removed: 25 words] | ADDED FIELD. CONFLICT. S17 (payout policy FAQ, also 'the increased cap is only available on new Trading Combine purchases'): DLL must be added at a NEW Combine purchase. S37 (T&C): [quote removed: 29 words] and [quote removed: 18 words] Stricter reading first. |
| R026 | global | combine_path_fixed_at_purchase | true | SOURCED | S06 | Paths cannot be changed after purchase. | ADDED FIELD. Standard vs No Activation Fee. |
| R027 | global | payout_path_fixed_at_activation | true | SOURCED | S14 | Once you select XFA Consistency or Standard, that choice cannot be changed either. | ADDED FIELD. Chosen at XFA activation; size also fixed. |
| R028 | global | dll_fixed_at_purchase | true | SOURCED | S12 | Daily Loss Limit at checkout is fixed (no changes later) | ADDED FIELD. 'Applies to your Express Funded Account after you pass'. B2F: 'The DLL stays with the account for its full lifetime' (S18). |
| R029 | global | combine_consistency_inclusive | false | CONFLICT | S07 | [quote removed: 18 words] | ADDED FIELD. CONFLICT on the boundary only. S07 and S29 say 'below 55%'; S13 says 'must stay at or below 55%' and '55% is a hard line. It is not rounded, and there is no buffer.' Stricter (strict <) first. |
| R030 | global | xfa_consistency_inclusive | true | SOURCED | S13 | Your Consistency % must be 40% or below to be Payout eligible. This is not rounded. | ADDED FIELD. |
| R031 | global | trading_day_start_ct | 17:00 | SOURCED | S07 | [quote removed: 16 words] | ADDED FIELD. |
| R032 | global | flat_by_ct | 15:10 | SOURCED | S04 | [quote removed: 19 words] | ADDED FIELD. Auto-flatten 'about ten seconds prior to the closing bell at 3:10 PM CT' (S04 §27). |
| R033 | global | payout_day_lock_ct | 16:00 | SOURCED | S17 | A day locks in at 4:00 PM CT. | ADDED FIELD. Winning/traded days for payout eligibility lock at 4:00 PM CT (S17), while the trading day ends 3:10 PM CT and the Combine best day locks at 3:10 PM CT (S13). |
| R034 | global | scaling_updates_next_session_only | true | SOURCED | S16 | Your max contracts do not increase mid-session. | ADDED FIELD. Tier set from balance for the next session; a payout that drops the balance lowers the tier (S17). |
| R035 | global | scaling_overage_grace_seconds | 10 | SOURCED | S16 | Errors corrected in under 10 seconds are ignored. | ADDED FIELD. 'Leave too many contracts on for 10+ seconds and your account may be reviewed.' |
| R036 | global | micros_per_mini | 10 | SOURCED | S07 | Micros and minis count at a 10:1 ratio. | ADDED FIELD. MES counts 1/10 of a mini. |
| R037 | global | trade_copier_allowed | true | SOURCED | S07 | You can also use a trade copier to duplicate trades across multiple accounts. | ADDED FIELD. Combine and XFA only. Lead account must have the lowest Maximum Position Size (S41). |
| R038 | global | trade_copier_max_buying_power_usd | 750000.0 | SOURCED | S14 | Yes, up to $750K buying power using a trade copier. | ADDED FIELD. = 5 x 150K. |
| R039 | global | cross_account_hedging_allowed | false | SOURCED | S21 | Cross-account hedging is prohibited at Topstep. | ADDED FIELD. Same or correlated instrument (e.g. MES/ES), any overlap, even brief or unintentional; tracked at trader level. |
| R040 | global | news_flatten_required | false | SOURCED | S22 | Topstep doesn't require you to flatten positions during economic releases — in SIM or Funded Accounts. | ADDED FIELD. But trading full Maximum Position Size into a scheduled major news event is prohibited (P06). |
| R041 | global | automated_trading_allowed | true | SOURCED | S26 | [quote removed: 25 words] | ADDED FIELD. Combine and XFA only (LFA: no API). |
| R042 | global | vps_allowed | false | SOURCED | S26 | The use of VPS, VPNs, and remote servers is prohibited by Topstep's Terms of Use. | ADDED FIELD. 'All trading activity must originate from your personal device.' A private server may not place, modify or cancel orders. |
| R043 | global | api_access_monthly_usd | 14.5 | SOURCED | S26 | Topstep Traders get 50% off with code topstep — that's $14.50/month | ADDED FIELD. List price $29/month; billed by Sim2Funded Solutions, separately from Topstep. |
| R044 | global | payout_fee_usd.ach | 30.0 | SOURCED | S17 | ACH \| US banks only \| 1-3 business days \| $30 | ADDED FIELD. Per payout; bank/service fees extra. |
| R045 | global | payout_fee_usd.wire | 30.0 | SOURCED | S17 | Wire/SWIFT \| International \| 5-10 business days \| $30 | ADDED FIELD. Per payout; bank/service fees extra. |
| R046 | global | payout_fee_usd.wise | 0.0 | SOURCED | S17 | Wise \| China, Canada, UK \| 1-3 business days \| No Topstep fee** | ADDED FIELD. Per payout; bank/service fees extra. |
| R047 | global | payout_fee_usd.aeropay | 0.0 | SOURCED | S17 | Aeropay \| US banks only \| Instant after approval \| No Topstep fee** | ADDED FIELD. Per payout; bank/service fees extra. |
| R048 | global | reset_credit_expiry_days | 365 | SOURCED | S09 | Credits issued on or after 12/11/2025 — expire 1 year after added | ADDED FIELD. '1 year' read as 365 days. |
| R049 | global | combine_count_limit | null | SOURCED | S07 | There's no limit to the number of Trading Combines you can have. | ADDED FIELD. But 'Excessive purchases of Trading Combines or Resets' is Prohibited Conduct (S24) and an FTP trigger (S34); no threshold published. |
| R050 | global | pass_at_xfa_limit | on_hold | SOURCED | S14 | [quote removed: 19 words] | ADDED FIELD. S15: at 5 active XFAs or with an LFA the activation button is greyed out. |
| R051 | global | b2f_eligible_counts_toward_xfa_limit | false | SOURCED | S18 | The eligible XFA does not count toward your 5-account limit during the 30-day window. | ADDED FIELD. Counts again once the fee is paid. |
| R052 | global | b2f_tradable_next_session | true | SOURCED | S18 | [quote removed: 18 words] | ADDED FIELD. Everything resets to zero; MLL back to -MLL. |
| R053 | global | combine_mll_breach_effect | ineligible_until_reset | SOURCED | S11 | [quote removed: 19 words] | ADDED FIELD. Subscription keeps rebilling; a Reset Credit arrives at rebill (S08). |
| R054 | global | xfa_mll_breach_effect | closed | SOURCED | S11 | Your account is permanently closed. | ADDED FIELD. Wording differs on timing: S11 'liquidated immediately'; S14 'liquidated and closed at the end of the day'. Both close the XFA. |
| R055 | global | xfa_tradable_after_pass | next_session_after_activation | SOURCED | S07 | [quote removed: 27 words] | ADDED FIELD. S14: 'Minutes after paying the Activation Fee.' Status update up to 30 minutes (S07). No activation deadline published. |
| R056 | global | xfa_voluntary_close_payout_frac | 0.5 | SOURCED | S35 | [quote removed: 35 words] | ADDED FIELD. Only on the www XFA rules page ('Last updated: June 26, 2025', partly stale: still shows the 7-day B2F window). Help centre silent. |
| R057 | global | xfa_voluntary_close_payout_cap_usd | 5000.0 | SOURCED | S35 | [quote removed: 35 words] | ADDED FIELD. Same stale-page caveat; cap not size-specific on that page. |
| R058 | global | xfa_min_payout_balance_after_first_required | true | CONFLICT | S17 | [quote removed: 20 words] | ADDED FIELD. CONFLICT. S35 (www, 'Last updated: June 26, 2025'): 'After the first payout, a Minimum Payout Balance must be met for subsequent payouts.' No amount is published anywhere, so the stricter reading cannot be simulated; S38 (www NAF widget) says 'Maintain your balance between payouts'. The help centre (S17, 2026-09-30) states only the $0.01 net-profit rule. Stricter reading first per schema, but it cannot be simulated without an amount; the help-centre reading (False) is the only modelable one. Lead decides. |
| R059 | global | rtp_trigger_multiple_mll_same_day | true | SOURCED | S31 | Multiple accounts hit the Maximum Loss Limit in one day | ADDED FIELD. Listed under 'You may need the Responsible Trading Program if:'; placement is discretionary after Risk Team review. |
| R060 | global | rtp_forces_dll_and_consistency_xfa | true | SOURCED | S31 | All new Trading Combines® and XFAs automatically get a Daily Loss Limit (DLL ) : | ADDED FIELD. 'Standard XFA is unavailable until RTP is completed'; exit requires an LFA and $10,000 LFA profit. |
| R061 | global | ftp_recycling_threshold | null | UNSOURCED |  |  | ADDED FIELD. S34 lists 'Excessive Resets and Trading Combine purchases' and 'Activating and losing many Express Funded Accounts in a short period of time' (Slowdown Path; no new Combines, Resets or B2F) and 'Excessive recycling of Trading Combines® or XFAs' (Corrective Path: all accounts closed, pending payouts denied, 1 x 50K account limit). No number is published. |
| R062 | 50K | combine.monthly_price_usd.standard | 49.0 | SOURCED | S06 | 50K \| $49/month \| $95/month | Trading Combine table: Account Size \| Standard Path \| No Activation Fee Path. Prices exclude sales tax. |
| R063 | 50K | combine.monthly_price_usd.no_activation_fee | 95.0 | SOURCED | S06 | 50K \| $49/month \| $95/month | Same table, No Activation Fee Path column. |
| R064 | 50K | combine.reset_price_usd.standard | 49.0 | SOURCED | S06 | 50K \| $49 \| $95 | Reset Pricing table, Standard Path column. |
| R065 | 50K | combine.reset_price_usd.no_activation_fee | 95.0 | SOURCED | S06 | 50K \| $49 \| $95 | Reset Pricing table, No Activation Fee Path column. |
| R066 | 50K | combine.dll_discount_monthly_usd.standard | null | INFERRED | S06 | [quote removed: 23 words] | The discount table lists only the No Activation Fee Trading Combine and Back2Funded; no Standard-path Combine discount is stated, so null. The www NAF widget (S38) shows the Standard price unchanged with the DLL toggle on. |
| R067 | 50K | combine.dll_discount_monthly_usd.no_activation_fee | 10.0 | SOURCED | S06 | $10 off → 50K | 'Discount recurs monthly.' (S06). Net NAF+DLL monthly = NAF price minus this (S38 widget shows $85 / $129 / $199). |
| R068 | 50K | combine.profit_target_usd | 3000.0 | SOURCED | S13 | $50K \| $3,000 \| Less than $1,650 | Best Day Recommendations table: Account Size \| Profit Target \| Best Day Recommendation. Same targets on S38 and S20 (LFA unlock targets 'mirror' the Combine target). |
| R069 | 50K | combine.mll_usd | 2000.0 | SOURCED | S11 | Account Size \| Maximum Loss Limit \| $50K \| $2,000 \| $100K \| $3,000 \| $150K \| $4,500 |  |
| R070 | 50K | combine.mll_trail | eod | SOURCED | S11 | [quote removed: 26 words] | Trails on end-of-day balance; breach is checked in real time on realized + unrealized P&L ('monitored in real time throughout the session'). |
| R071 | 50K | combine.mll_floor_max_rel_usd | 0.0 | SOURCED | S11 | [quote removed: 26 words] | Floor stops trailing once it reaches the starting balance, i.e. +0 relative to the start. |
| R072 | 50K | combine.dll_usd | null | SOURCED | S12 | [quote removed: 16 words] | No mandatory Combine DLL. The optional DLL amount is in combine.dll_option_usd (added field). In RTP the DLL is forced (S31). |
| R073 | 50K | combine.dll_option_usd | 1000.0 | SOURCED | S12 | $50K Account: $1,000 | ADDED FIELD. DLL chosen at checkout; 'fixed (no changes later)'; hit = flatten, cancel, no new trades until 5 PM CT; not a rule violation. |
| R074 | 50K | combine.consistency.type | best_day_max_frac_of_profit | SOURCED | S13 | [quote removed: 27 words] | Formula on S13: 'Best Day Profit ÷ Total Profit = Best Day %'. Exceeding raises the target to Best Day ÷ 0.55. Best day locks at 3:10 PM CT; losses do not reset it. |
| R075 | 50K | combine.consistency.frac | 0.55 | SOURCED | S13 | [quote removed: 24 words] | Boundary wording conflicts (at or below vs below): see global.combine_consistency_inclusive. |
| R076 | 50K | combine.min_trading_days | 2 | SOURCED | S07 | [quote removed: 20 words] |  |
| R077 | 50K | combine.max_minis | 5 | SOURCED | S07 | Account Size \| Max Contracts \| Max Micros \| $50K \| 5 \| 50 \| $100K \| 10 \| 100 \| $150K \| 15 \| 150 | Micros and minis count at a 10:1 ratio (S07). |
| R078 | 50K | activation_fee_usd.standard | 149.0 | SOURCED | S06 | [quote removed: 19 words] | Same for all sizes. |
| R079 | 50K | activation_fee_usd.no_activation_fee | 0.0 | SOURCED | S06 | [quote removed: 19 words] |  |
| R080 | 50K | xfa.start_balance_usd | 0.0 | SOURCED | S14 | Your balance starts at $0 and grows from your trading profits. |  |
| R081 | 50K | xfa.mll_usd | 2000.0 | SOURCED | S11 | [quote removed: 23 words] | XFA MLL equals the Combine MLL amount; floor starts at -MLL. |
| R082 | 50K | xfa.mll_trail | eod | SOURCED | S11 | [quote removed: 26 words] | Same trailing text applies to all account types; [quote removed: 19 words] |
| R083 | 50K | xfa.mll_floor_lock_usd | 0.0 | SOURCED | S11 | [quote removed: 23 words] |  |
| R084 | 50K | xfa.mll_after_first_payout_usd | 0.0 | SOURCED | S11 | [quote removed: 16 words] | S17 agrees: [quote removed: 18 words] |
| R085 | 50K | xfa.dll_option_usd | 1000.0 | SOURCED | S12 | $50K Account: $1,000 | Optional; set at Combine checkout it carries into the XFA (S06 'The DLL is fixed and carried into your XFA when you pass.'); can also be added at XFA activation/reactivation checkout (S12). |
| R086 | 50K | xfa.scaling.0.below_usd | 1500.0 | SOURCED | S40 | Below $1,500 \| 2 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R087 | 50K | xfa.scaling.0.max_minis | 2 | SOURCED | S40 | Below $1,500 \| 2 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R088 | 50K | xfa.scaling.1.below_usd | 2000.0 | SOURCED | S40 | $1,500 - $2,000 \| 3 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R089 | 50K | xfa.scaling.1.max_minis | 3 | SOURCED | S40 | $1,500 - $2,000 \| 3 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R090 | 50K | xfa.scaling.2.below_usd | null | SOURCED | S40 | Above $2,000 \| 5 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R091 | 50K | xfa.scaling.2.max_minis | 5 | SOURCED | S40 | Above $2,000 \| 5 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R092 | 50K | xfa.scaling_boundary | lower | UNSOURCED |  |  | Not stated. Image labels share endpoints ('$1,500 - $2,000' and '$2,000 - $3,000'); 'Below $1,500' puts exactly $1,500 in tier 2, while 'Above $2,000' (50K) puts exactly $2,000 in the 3-lot tier. S32 (restricted products) writes thresholds as '$1,500 balance = 2 minis', '$2,000 balance = 3 minis', which suggests a balance exactly at a threshold takes the upper tier. Conservative reading first. |
| R093 | 50K | xfa.payout.standard.winning_day_usd | 150.0 | SOURCED | S17 | 5 winning days of $150+ Net P&L. | Days need not be consecutive; 'A day locks in at 4:00 PM CT.' |
| R094 | 50K | xfa.payout.standard.winning_days | 5 | SOURCED | S17 | 5 winning days of $150+ Net P&L. |  |
| R095 | 50K | xfa.payout.standard.frac_of_balance | 0.5 | SOURCED | S17 | Max Payout per request: 50% of your account balance up to the cap below. |  |
| R096 | 50K | xfa.payout.standard.cap_usd | 2000.0 | SOURCED | S17 | Account Size \| XFA Standard \| XFA Consistency \| $50K \| $2,000 \| $3,000 \| $100K \| $3,000 \| $4,000 \| $150K \| $5,000 \| $6,000 | Per request. |
| R097 | 50K | xfa.payout.standard.cap_usd_dll | 4000.0 | SOURCED | S17 | $50K \| Standard \| $2,000 \| $4,000 | Limited Time Offering table (Account \| Path \| Current Cap \| With DLL (new)). Still live: S37 'No end date has been established at this time.' Eligibility wording conflicts: see global.dll_cap_requires_dll_at_combine_purchase. |
| R098 | 50K | xfa.payout.standard.net_positive_since_last | true | SOURCED | S17 | [quote removed: 23 words] |  |
| R099 | 50K | xfa.payout.consistency.traded_days | 3 | SOURCED | S17 | 3 trading days with at least 1 trade per day. |  |
| R100 | 50K | xfa.payout.consistency.best_day_max_frac | 0.4 | SOURCED | S17 | Your largest single day cannot exceed 40% of your total net profit. | Inclusive: S13 'Your Consistency % must be 40% or below to be Payout eligible. This is not rounded.' Window resets after each payout request. |
| R101 | 50K | xfa.payout.consistency.frac_of_balance | 0.5 | SOURCED | S17 | Max Payout per request: 50% of your account balance up to the cap below. |  |
| R102 | 50K | xfa.payout.consistency.cap_usd | 3000.0 | SOURCED | S17 | Account Size \| XFA Standard \| XFA Consistency \| $50K \| $2,000 \| $3,000 \| $100K \| $3,000 \| $4,000 \| $150K \| $5,000 \| $6,000 | Per request. |
| R103 | 50K | xfa.payout.consistency.cap_usd_dll | 6000.0 | SOURCED | S17 | $50K \| Consistency \| $3,000 \| $6,000 | As standard.cap_usd_dll. |
| R104 | 50K | xfa.payout.consistency.net_positive_since_last | true | INFERRED | S17 | [quote removed: 34 words] | General payout FAQ (not path-specific); the Consistency % (largest day ÷ total net profit of the window) also needs positive window profit (S14: 'Consistency tracking only appears on your dashboard once you have positive net profit.'). |
| R105 | 50K | xfa.payout_count_limit | null | UNSOURCED |  |  | No XFA payout-count cap found on any fetched page. S19 says call-up does not need 5 payouts ('Do I need 5 payouts to move to Live? No.'). Only reading: no limit. |
| R106 | 50K | xfa.back2funded.price_usd | 599.0 | SOURCED | S18 | Account Size \| Reactivation Fee \| $50K XFA \| $599 \| $100K XFA \| $699 \| $150K XFA \| $829 | Prices exclude sales tax. S06 agrees. |
| R107 | 50K | xfa.back2funded.dll_discount_usd | 50.0 | SOURCED | S18 | $50 off → 50K (DLL: $1,000) | [quote removed: 19 words] Applies automatically if the DLL was set on the Combine. |
| R108 | 50K | xfa.back2funded.max_per_xfa | 2 | SOURCED | S18 | Up to 2 Reactivations per Express Funded Account. |  |
| R109 | 50K | xfa.back2funded.before_first_payout_only | true | SOURCED | S18 | Once a Payout is taken from an XFA, it is no longer eligible for Back2Funded. | Exception: Shoulder Tap XFAs (post-LFA) are B2F-eligible (S18). FTP traders cannot use B2F. |
| R110 | 50K | xfa.back2funded.window_calendar_days | 30 | SOURCED | S18 | You have 30 calendar days from account closure to decide | Superseded wording: www XFA rules page (S35, 'Last updated: June 26, 2025') still says 7 calendar days; S18 states 'On May 29th, 2026, the Reactivation window increased from 7 days to 30 days!'. Not treated as a live conflict. |
| R111 | 100K | combine.monthly_price_usd.standard | 99.0 | SOURCED | S06 | 100K \| $99/month \| $149/month | Trading Combine table: Account Size \| Standard Path \| No Activation Fee Path. Prices exclude sales tax. |
| R112 | 100K | combine.monthly_price_usd.no_activation_fee | 149.0 | SOURCED | S06 | 100K \| $99/month \| $149/month | Same table, No Activation Fee Path column. |
| R113 | 100K | combine.reset_price_usd.standard | 99.0 | SOURCED | S06 | 100K \| $99 \| $149 | Reset Pricing table, Standard Path column. |
| R114 | 100K | combine.reset_price_usd.no_activation_fee | 149.0 | SOURCED | S06 | 100K \| $99 \| $149 | Reset Pricing table, No Activation Fee Path column. |
| R115 | 100K | combine.dll_discount_monthly_usd.standard | null | INFERRED | S06 | [quote removed: 23 words] | The discount table lists only the No Activation Fee Trading Combine and Back2Funded; no Standard-path Combine discount is stated, so null. The www NAF widget (S38) shows the Standard price unchanged with the DLL toggle on. |
| R116 | 100K | combine.dll_discount_monthly_usd.no_activation_fee | 20.0 | SOURCED | S06 | $20 off → 100K | 'Discount recurs monthly.' (S06). Net NAF+DLL monthly = NAF price minus this (S38 widget shows $85 / $129 / $199). |
| R117 | 100K | combine.profit_target_usd | 6000.0 | SOURCED | S13 | $100K \| $6,000 \| Less than $3,300 | Best Day Recommendations table: Account Size \| Profit Target \| Best Day Recommendation. Same targets on S38 and S20 (LFA unlock targets 'mirror' the Combine target). |
| R118 | 100K | combine.mll_usd | 3000.0 | SOURCED | S11 | Account Size \| Maximum Loss Limit \| $50K \| $2,000 \| $100K \| $3,000 \| $150K \| $4,500 |  |
| R119 | 100K | combine.mll_trail | eod | SOURCED | S11 | [quote removed: 26 words] | Trails on end-of-day balance; breach is checked in real time on realized + unrealized P&L ('monitored in real time throughout the session'). |
| R120 | 100K | combine.mll_floor_max_rel_usd | 0.0 | SOURCED | S11 | [quote removed: 26 words] | Floor stops trailing once it reaches the starting balance, i.e. +0 relative to the start. |
| R121 | 100K | combine.dll_usd | null | SOURCED | S12 | [quote removed: 16 words] | No mandatory Combine DLL. The optional DLL amount is in combine.dll_option_usd (added field). In RTP the DLL is forced (S31). |
| R122 | 100K | combine.dll_option_usd | 2000.0 | SOURCED | S12 | $100K Account: $2,000 | ADDED FIELD. DLL chosen at checkout; 'fixed (no changes later)'; hit = flatten, cancel, no new trades until 5 PM CT; not a rule violation. |
| R123 | 100K | combine.consistency.type | best_day_max_frac_of_profit | SOURCED | S13 | [quote removed: 27 words] | Formula on S13: 'Best Day Profit ÷ Total Profit = Best Day %'. Exceeding raises the target to Best Day ÷ 0.55. Best day locks at 3:10 PM CT; losses do not reset it. |
| R124 | 100K | combine.consistency.frac | 0.55 | SOURCED | S13 | [quote removed: 24 words] | Boundary wording conflicts (at or below vs below): see global.combine_consistency_inclusive. |
| R125 | 100K | combine.min_trading_days | 2 | SOURCED | S07 | [quote removed: 20 words] |  |
| R126 | 100K | combine.max_minis | 10 | SOURCED | S07 | Account Size \| Max Contracts \| Max Micros \| $50K \| 5 \| 50 \| $100K \| 10 \| 100 \| $150K \| 15 \| 150 | Micros and minis count at a 10:1 ratio (S07). |
| R127 | 100K | activation_fee_usd.standard | 149.0 | SOURCED | S06 | [quote removed: 19 words] | Same for all sizes. |
| R128 | 100K | activation_fee_usd.no_activation_fee | 0.0 | SOURCED | S06 | [quote removed: 19 words] |  |
| R129 | 100K | xfa.start_balance_usd | 0.0 | SOURCED | S14 | Your balance starts at $0 and grows from your trading profits. |  |
| R130 | 100K | xfa.mll_usd | 3000.0 | SOURCED | S11 | Account Size \| Starting MLL \| $50K XFA \| -$2,000 \| $100K XFA \| -$3,000 \| $150K XFA \| -$4,500 | XFA MLL equals the Combine MLL amount; floor starts at -MLL. |
| R131 | 100K | xfa.mll_trail | eod | SOURCED | S11 | [quote removed: 26 words] | Same trailing text applies to all account types; [quote removed: 19 words] |
| R132 | 100K | xfa.mll_floor_lock_usd | 0.0 | SOURCED | S11 | [quote removed: 20 words] |  |
| R133 | 100K | xfa.mll_after_first_payout_usd | 0.0 | SOURCED | S11 | [quote removed: 16 words] | S17 agrees: [quote removed: 18 words] |
| R134 | 100K | xfa.dll_option_usd | 2000.0 | SOURCED | S12 | $100K Account: $2,000 | Optional; set at Combine checkout it carries into the XFA (S06 'The DLL is fixed and carried into your XFA when you pass.'); can also be added at XFA activation/reactivation checkout (S12). |
| R135 | 100K | xfa.scaling.0.below_usd | 1500.0 | SOURCED | S40 | Below $1,500 \| 3 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R136 | 100K | xfa.scaling.0.max_minis | 3 | SOURCED | S40 | Below $1,500 \| 3 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R137 | 100K | xfa.scaling.1.below_usd | 2000.0 | SOURCED | S40 | $1,500 - $2,000 \| 4 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R138 | 100K | xfa.scaling.1.max_minis | 4 | SOURCED | S40 | $1,500 - $2,000 \| 4 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R139 | 100K | xfa.scaling.2.below_usd | 3000.0 | SOURCED | S40 | $2,000 - $3,000 \| 5 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R140 | 100K | xfa.scaling.2.max_minis | 5 | SOURCED | S40 | $2,000 - $3,000 \| 5 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R141 | 100K | xfa.scaling.3.below_usd | null | SOURCED | S40 | Above $3,000 \| 10 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R142 | 100K | xfa.scaling.3.max_minis | 10 | SOURCED | S40 | Above $3,000 \| 10 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R143 | 100K | xfa.scaling_boundary | lower | UNSOURCED |  |  | Not stated. Image labels share endpoints ('$1,500 - $2,000' and '$2,000 - $3,000'); 'Below $1,500' puts exactly $1,500 in tier 2, while 'Above $2,000' (50K) puts exactly $2,000 in the 3-lot tier. S32 (restricted products) writes thresholds as '$1,500 balance = 2 minis', '$2,000 balance = 3 minis', which suggests a balance exactly at a threshold takes the upper tier. Conservative reading first. |
| R144 | 100K | xfa.payout.standard.winning_day_usd | 150.0 | SOURCED | S17 | 5 winning days of $150+ Net P&L. | Days need not be consecutive; 'A day locks in at 4:00 PM CT.' |
| R145 | 100K | xfa.payout.standard.winning_days | 5 | SOURCED | S17 | 5 winning days of $150+ Net P&L. |  |
| R146 | 100K | xfa.payout.standard.frac_of_balance | 0.5 | SOURCED | S17 | Max Payout per request: 50% of your account balance up to the cap below. |  |
| R147 | 100K | xfa.payout.standard.cap_usd | 3000.0 | SOURCED | S17 | Account Size \| XFA Standard \| XFA Consistency \| $50K \| $2,000 \| $3,000 \| $100K \| $3,000 \| $4,000 \| $150K \| $5,000 \| $6,000 | Per request. |
| R148 | 100K | xfa.payout.standard.cap_usd_dll | 6000.0 | SOURCED | S17 | $100K \| Standard \| $3,000 \| $6,000 | Limited Time Offering table (Account \| Path \| Current Cap \| With DLL (new)). Still live: S37 'No end date has been established at this time.' Eligibility wording conflicts: see global.dll_cap_requires_dll_at_combine_purchase. |
| R149 | 100K | xfa.payout.standard.net_positive_since_last | true | SOURCED | S17 | [quote removed: 23 words] |  |
| R150 | 100K | xfa.payout.consistency.traded_days | 3 | SOURCED | S17 | 3 trading days with at least 1 trade per day. |  |
| R151 | 100K | xfa.payout.consistency.best_day_max_frac | 0.4 | SOURCED | S17 | Your largest single day cannot exceed 40% of your total net profit. | Inclusive: S13 'Your Consistency % must be 40% or below to be Payout eligible. This is not rounded.' Window resets after each payout request. |
| R152 | 100K | xfa.payout.consistency.frac_of_balance | 0.5 | SOURCED | S17 | Max Payout per request: 50% of your account balance up to the cap below. |  |
| R153 | 100K | xfa.payout.consistency.cap_usd | 4000.0 | SOURCED | S17 | Account Size \| XFA Standard \| XFA Consistency \| $50K \| $2,000 \| $3,000 \| $100K \| $3,000 \| $4,000 \| $150K \| $5,000 \| $6,000 | Per request. |
| R154 | 100K | xfa.payout.consistency.cap_usd_dll | 8000.0 | SOURCED | S17 | $100K \| Consistency \| $4,000 \| $8,000 | As standard.cap_usd_dll. |
| R155 | 100K | xfa.payout.consistency.net_positive_since_last | true | INFERRED | S17 | [quote removed: 34 words] | General payout FAQ (not path-specific); the Consistency % (largest day ÷ total net profit of the window) also needs positive window profit (S14: 'Consistency tracking only appears on your dashboard once you have positive net profit.'). |
| R156 | 100K | xfa.payout_count_limit | null | UNSOURCED |  |  | No XFA payout-count cap found on any fetched page. S19 says call-up does not need 5 payouts ('Do I need 5 payouts to move to Live? No.'). Only reading: no limit. |
| R157 | 100K | xfa.back2funded.price_usd | 699.0 | SOURCED | S18 | Account Size \| Reactivation Fee \| $50K XFA \| $599 \| $100K XFA \| $699 \| $150K XFA \| $829 | Prices exclude sales tax. S06 agrees. |
| R158 | 100K | xfa.back2funded.dll_discount_usd | 50.0 | SOURCED | S18 | $50 off → 100K (DLL: $2,000) | [quote removed: 19 words] Applies automatically if the DLL was set on the Combine. |
| R159 | 100K | xfa.back2funded.max_per_xfa | 2 | SOURCED | S18 | Up to 2 Reactivations per Express Funded Account. |  |
| R160 | 100K | xfa.back2funded.before_first_payout_only | true | SOURCED | S18 | Once a Payout is taken from an XFA, it is no longer eligible for Back2Funded. | Exception: Shoulder Tap XFAs (post-LFA) are B2F-eligible (S18). FTP traders cannot use B2F. |
| R161 | 100K | xfa.back2funded.window_calendar_days | 30 | SOURCED | S18 | You have 30 calendar days from account closure to decide | Superseded wording: www XFA rules page (S35, 'Last updated: June 26, 2025') still says 7 calendar days; S18 states 'On May 29th, 2026, the Reactivation window increased from 7 days to 30 days!'. Not treated as a live conflict. |
| R162 | 150K | combine.monthly_price_usd.standard | 199.0 | SOURCED | S06 | 150K \| $199/month \| $229/month | Trading Combine table: Account Size \| Standard Path \| No Activation Fee Path. Prices exclude sales tax. |
| R163 | 150K | combine.monthly_price_usd.no_activation_fee | 229.0 | SOURCED | S06 | 150K \| $199/month \| $229/month | Same table, No Activation Fee Path column. |
| R164 | 150K | combine.reset_price_usd.standard | 199.0 | SOURCED | S06 | 150K \| $199 \| $229 | Reset Pricing table, Standard Path column. |
| R165 | 150K | combine.reset_price_usd.no_activation_fee | 229.0 | SOURCED | S06 | 150K \| $199 \| $229 | Reset Pricing table, No Activation Fee Path column. |
| R166 | 150K | combine.dll_discount_monthly_usd.standard | null | INFERRED | S06 | [quote removed: 23 words] | The discount table lists only the No Activation Fee Trading Combine and Back2Funded; no Standard-path Combine discount is stated, so null. The www NAF widget (S38) shows the Standard price unchanged with the DLL toggle on. |
| R167 | 150K | combine.dll_discount_monthly_usd.no_activation_fee | 30.0 | SOURCED | S06 | $30 off → 150K | 'Discount recurs monthly.' (S06). Net NAF+DLL monthly = NAF price minus this (S38 widget shows $85 / $129 / $199). |
| R168 | 150K | combine.profit_target_usd | 9000.0 | SOURCED | S13 | $150K \| $9,000 \| Less than $4,950 | Best Day Recommendations table: Account Size \| Profit Target \| Best Day Recommendation. Same targets on S38 and S20 (LFA unlock targets 'mirror' the Combine target). |
| R169 | 150K | combine.mll_usd | 4500.0 | SOURCED | S11 | Account Size \| Maximum Loss Limit \| $50K \| $2,000 \| $100K \| $3,000 \| $150K \| $4,500 |  |
| R170 | 150K | combine.mll_trail | eod | SOURCED | S11 | [quote removed: 26 words] | Trails on end-of-day balance; breach is checked in real time on realized + unrealized P&L ('monitored in real time throughout the session'). |
| R171 | 150K | combine.mll_floor_max_rel_usd | 0.0 | SOURCED | S11 | [quote removed: 26 words] | Floor stops trailing once it reaches the starting balance, i.e. +0 relative to the start. |
| R172 | 150K | combine.dll_usd | null | SOURCED | S12 | [quote removed: 16 words] | No mandatory Combine DLL. The optional DLL amount is in combine.dll_option_usd (added field). In RTP the DLL is forced (S31). |
| R173 | 150K | combine.dll_option_usd | 3000.0 | SOURCED | S12 | $150K Account: $3,000 | ADDED FIELD. DLL chosen at checkout; 'fixed (no changes later)'; hit = flatten, cancel, no new trades until 5 PM CT; not a rule violation. |
| R174 | 150K | combine.consistency.type | best_day_max_frac_of_profit | SOURCED | S13 | [quote removed: 27 words] | Formula on S13: 'Best Day Profit ÷ Total Profit = Best Day %'. Exceeding raises the target to Best Day ÷ 0.55. Best day locks at 3:10 PM CT; losses do not reset it. |
| R175 | 150K | combine.consistency.frac | 0.55 | SOURCED | S13 | [quote removed: 24 words] | Boundary wording conflicts (at or below vs below): see global.combine_consistency_inclusive. |
| R176 | 150K | combine.min_trading_days | 2 | SOURCED | S07 | [quote removed: 20 words] |  |
| R177 | 150K | combine.max_minis | 15 | SOURCED | S07 | Account Size \| Max Contracts \| Max Micros \| $50K \| 5 \| 50 \| $100K \| 10 \| 100 \| $150K \| 15 \| 150 | Micros and minis count at a 10:1 ratio (S07). |
| R178 | 150K | activation_fee_usd.standard | 149.0 | SOURCED | S06 | [quote removed: 19 words] | Same for all sizes. |
| R179 | 150K | activation_fee_usd.no_activation_fee | 0.0 | SOURCED | S06 | [quote removed: 19 words] |  |
| R180 | 150K | xfa.start_balance_usd | 0.0 | SOURCED | S14 | Your balance starts at $0 and grows from your trading profits. |  |
| R181 | 150K | xfa.mll_usd | 4500.0 | SOURCED | S11 | Account Size \| Starting MLL \| $50K XFA \| -$2,000 \| $100K XFA \| -$3,000 \| $150K XFA \| -$4,500 | XFA MLL equals the Combine MLL amount; floor starts at -MLL. |
| R182 | 150K | xfa.mll_trail | eod | SOURCED | S11 | [quote removed: 26 words] | Same trailing text applies to all account types; [quote removed: 19 words] |
| R183 | 150K | xfa.mll_floor_lock_usd | 0.0 | SOURCED | S11 | [quote removed: 20 words] |  |
| R184 | 150K | xfa.mll_after_first_payout_usd | 0.0 | SOURCED | S11 | [quote removed: 16 words] | S17 agrees: [quote removed: 18 words] |
| R185 | 150K | xfa.dll_option_usd | 3000.0 | SOURCED | S12 | $150K Account: $3,000 | Optional; set at Combine checkout it carries into the XFA (S06 'The DLL is fixed and carried into your XFA when you pass.'); can also be added at XFA activation/reactivation checkout (S12). |
| R186 | 150K | xfa.scaling.0.below_usd | 1500.0 | SOURCED | S40 | Below $1,500 \| 3 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R187 | 150K | xfa.scaling.0.max_minis | 3 | SOURCED | S40 | Below $1,500 \| 3 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R188 | 150K | xfa.scaling.1.below_usd | 2000.0 | SOURCED | S40 | $1,500 - $2,000 \| 4 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R189 | 150K | xfa.scaling.1.max_minis | 4 | SOURCED | S40 | $1,500 - $2,000 \| 4 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R190 | 150K | xfa.scaling.2.below_usd | 3000.0 | SOURCED | S40 | $2,000 - $3,000 \| 5 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R191 | 150K | xfa.scaling.2.max_minis | 5 | SOURCED | S40 | $2,000 - $3,000 \| 5 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R192 | 150K | xfa.scaling.3.below_usd | 4500.0 | SOURCED | S40 | $3,000 - $4,500 \| 10 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R193 | 150K | xfa.scaling.3.max_minis | 10 | SOURCED | S40 | $3,000 - $4,500 \| 10 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R194 | 150K | xfa.scaling.4.below_usd | null | SOURCED | S40 | Above $4,500 \| 15 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R195 | 150K | xfa.scaling.4.max_minis | 15 | SOURCED | S40 | Above $4,500 \| 15 Lots | Transcribed by the worker FROM AN IMAGE (S40), not page text; the quote is checked against pages/scaling_xfa_charts.png.transcription.txt. 'Lots' = mini-contract equivalents; 1 Mini = 10 Micros (S16), so MES max = 10 x max_minis. |
| R196 | 150K | xfa.scaling_boundary | lower | UNSOURCED |  |  | Not stated. Image labels share endpoints ('$1,500 - $2,000' and '$2,000 - $3,000'); 'Below $1,500' puts exactly $1,500 in tier 2, while 'Above $2,000' (50K) puts exactly $2,000 in the 3-lot tier. S32 (restricted products) writes thresholds as '$1,500 balance = 2 minis', '$2,000 balance = 3 minis', which suggests a balance exactly at a threshold takes the upper tier. Conservative reading first. |
| R197 | 150K | xfa.payout.standard.winning_day_usd | 150.0 | SOURCED | S17 | 5 winning days of $150+ Net P&L. | Days need not be consecutive; 'A day locks in at 4:00 PM CT.' |
| R198 | 150K | xfa.payout.standard.winning_days | 5 | SOURCED | S17 | 5 winning days of $150+ Net P&L. |  |
| R199 | 150K | xfa.payout.standard.frac_of_balance | 0.5 | SOURCED | S17 | Max Payout per request: 50% of your account balance up to the cap below. |  |
| R200 | 150K | xfa.payout.standard.cap_usd | 5000.0 | SOURCED | S17 | Account Size \| XFA Standard \| XFA Consistency \| $50K \| $2,000 \| $3,000 \| $100K \| $3,000 \| $4,000 \| $150K \| $5,000 \| $6,000 | Per request. |
| R201 | 150K | xfa.payout.standard.cap_usd_dll | 10000.0 | SOURCED | S17 | $150K \| Standard \| $5,000 \| $10,000 | Limited Time Offering table (Account \| Path \| Current Cap \| With DLL (new)). Still live: S37 'No end date has been established at this time.' Eligibility wording conflicts: see global.dll_cap_requires_dll_at_combine_purchase. |
| R202 | 150K | xfa.payout.standard.net_positive_since_last | true | SOURCED | S17 | [quote removed: 23 words] |  |
| R203 | 150K | xfa.payout.consistency.traded_days | 3 | SOURCED | S17 | 3 trading days with at least 1 trade per day. |  |
| R204 | 150K | xfa.payout.consistency.best_day_max_frac | 0.4 | SOURCED | S17 | Your largest single day cannot exceed 40% of your total net profit. | Inclusive: S13 'Your Consistency % must be 40% or below to be Payout eligible. This is not rounded.' Window resets after each payout request. |
| R205 | 150K | xfa.payout.consistency.frac_of_balance | 0.5 | SOURCED | S17 | Max Payout per request: 50% of your account balance up to the cap below. |  |
| R206 | 150K | xfa.payout.consistency.cap_usd | 6000.0 | SOURCED | S17 | Account Size \| XFA Standard \| XFA Consistency \| $50K \| $2,000 \| $3,000 \| $100K \| $3,000 \| $4,000 \| $150K \| $5,000 \| $6,000 | Per request. |
| R207 | 150K | xfa.payout.consistency.cap_usd_dll | 12000.0 | SOURCED | S17 | $150K \| Consistency \| $6,000 \| $12,000 | As standard.cap_usd_dll. |
| R208 | 150K | xfa.payout.consistency.net_positive_since_last | true | INFERRED | S17 | [quote removed: 34 words] | General payout FAQ (not path-specific); the Consistency % (largest day ÷ total net profit of the window) also needs positive window profit (S14: 'Consistency tracking only appears on your dashboard once you have positive net profit.'). |
| R209 | 150K | xfa.payout_count_limit | null | UNSOURCED |  |  | No XFA payout-count cap found on any fetched page. S19 says call-up does not need 5 payouts ('Do I need 5 payouts to move to Live? No.'). Only reading: no limit. |
| R210 | 150K | xfa.back2funded.price_usd | 829.0 | SOURCED | S18 | Account Size \| Reactivation Fee \| $50K XFA \| $599 \| $100K XFA \| $699 \| $150K XFA \| $829 | Prices exclude sales tax. S06 agrees. |
| R211 | 150K | xfa.back2funded.dll_discount_usd | 50.0 | SOURCED | S18 | $50 off → 150K (DLL: $3,000) | [quote removed: 19 words] Applies automatically if the DLL was set on the Combine. |
| R212 | 150K | xfa.back2funded.max_per_xfa | 2 | SOURCED | S18 | Up to 2 Reactivations per Express Funded Account. |  |
| R213 | 150K | xfa.back2funded.before_first_payout_only | true | SOURCED | S18 | Once a Payout is taken from an XFA, it is no longer eligible for Back2Funded. | Exception: Shoulder Tap XFAs (post-LFA) are B2F-eligible (S18). FTP traders cannot use B2F. |
| R214 | 150K | xfa.back2funded.window_calendar_days | 30 | SOURCED | S18 | You have 30 calendar days from account closure to decide | Superseded wording: www XFA rules page (S35, 'Last updated: June 26, 2025') still says 7 calendar days; S18 states 'On May 29th, 2026, the Reactivation window increased from 7 days to 30 days!'. Not treated as a live conflict. |

## 4. Prohibited and restricted practices

| ID | Practice | Quote (verbatim) | Source | Applies to | Bot implication |
|---|---|---|---|---|---|
| P01 | [quote removed: 42 words] | S23 | combine, xfa | A bot must not run a blow-up-and-rotate funnel: high-risk attempts that hit the MLL and are immediately repeated on the next account. |
| P02 | [quote removed: 22 words] | S23 | lfa | Out of bot scope (no API on Live); a trader must not drain an LFA to return to XFAs. |
| P03 | [quote removed: 28 words] | S23 | combine, xfa, lfa | The bot's edge must come from market prediction, not from speed, order volume or platform behaviour. |
| P04 | [quote removed: 38 words] | S23 | combine, xfa, lfa | Backtest P&L must be achievable live; any result relying on SIM-only fills is at risk of being voided. |
| P05 | [quote removed: 19 words] | S23 | combine, xfa, lfa | Order prices must be at or inside the current BBO; the bot must not rest marketable orders through the book or post away-from-touch fills that SIM would fill. |
| P06 | Maximum position size into major news | Purposefully trading your full Maximum Position Size directly into a scheduled major news event. | S23 | combine, xfa, lfa | Before scheduled major releases (e.g. 7:30 AM CT employment, 1:00 PM CT FOMC) the bot must hold less than its full Maximum Position Size. |
| P07 | SIM fill exploitation: scalping algorithms | Running scalping algorithms designed to exploit unrealistic SIM fills | S23 | combine, xfa | No scalping logic whose edge depends on SIM fill mechanics. |
| P08 | SIM fill exploitation: queue position | Making hundreds of rapid trades to take advantage of preferential queue position in SIM | S23 | combine, xfa | Keep trade counts far below hundreds per day; no queue-position strategies. |
| P09 | SIM fill exploitation: gapped markets | [quote removed: 18 words] | S23 | combine, xfa | Do not fire orders into gaps or halts to catch stray fills. |
| P10 | SIM fill exploitation: no-slippage stops | Repeatedly exploiting the relative lack of slippage in SIM to achieve impossible stop-loss execution | S23 | combine, xfa | Simulated stops must carry live-like slippage; the strategy must not depend on SIM's slippage-free stops. |
| P11 | SIM fill exploitation: tight brackets / auto-breakeven | Using tight brackets or auto-breakeven to take advantage of favorable SIM fills | S23 | combine, xfa | Avoid very tight bracket and auto-breakeven management whose results depend on SIM fills. |
| P12 | SIM abuse profile (scale) | [quote removed: 24 words] | S23 | combine, xfa | Average holding times should be minutes or longer and daily trade counts low. |
| P13 | Simulated-environment edge (Terms §27) | [quote removed: 53 words] | S04 | combine, xfa | Same constraint stated contractually; violations can void a pass. |
| P14 | Gaming the evaluation / payout forfeiture (Terms §27) | [quote removed: 69 words] | S04 | combine, xfa, lfa | One finding can forfeit withdrawals on every account; the simulator should treat a finding as total loss across all accounts. |
| P15 | Circumventing targets and rules (Terms §27) | [quote removed: 33 words] | S04 | combine | Rule-gaming patterns (e.g. engineering exactly-at-limit consistency days) may be judged circumvention even when unintentional. |
| P16 | High-frequency / short-term trades and opposite positions (Terms §27) | [quote removed: 63 words] | S04 | combine, xfa, lfa | No HFT and no simultaneous opposite positions across connected accounts. |
| P17 | HFT prohibition for API bots | [quote removed: 25 words] | S26 | combine, xfa | Bots are allowed but must not be high-frequency; no numeric HFT threshold is published. |
| P18 | Cross-account hedging (single user) | Cross-account hedging (single-user) — holding opposite positions across multiple accounts simultaneously | S24 | combine, xfa, lfa | All accounts run by the bot must hold the same direction in MES/ES (and correlated index products) at every moment; flatten before reversing. |
| P19 | Hedging enforcement and finality | Opposing positions are prohibited even if the overlap is brief or unintentional. | S21 | combine, xfa, lfa | A copier/bot reversal that briefly leaves one account long and another short is a violation; confirmed violations are final and closed accounts lose payouts. |
| P20 | Coordinated trading with others | [quote removed: 29 words] | S24 | combine, xfa, lfa | The bot must not be shared with or mirrored by other people's accounts. |
| P21 | Same strategy in concert with others (Terms §27) | [quote removed: 42 words] | S04 | combine, xfa, lfa | Selling or sharing the bot's signals to other Topstep traders risks a violation for all of them. |
| P22 | Price exploitation | Price exploitation — strategies designed to exploit errors in price display or data feed delays | S24 | combine, xfa, lfa | No latency-arbitrage or stale-quote logic. |
| P23 | External or slow data feed | Using an external or slow data feed to trade | S24 | combine, xfa, lfa | Signals may use external data, but order decisions must not exploit a feed that differs from or lags TopstepX's prices (Terms §27 wording: 'Performing trades using an external or slow Data feed;'). |
| P24 | Disruptive practices / spoofing | Disruptive practices — including spoofing | S24 | combine, xfa, lfa | No orders placed without intent to execute; no layering. |
| P25 | Exploiting platform deficiencies | [quote removed: 17 words] | S24 | combine, xfa, lfa | Do not depend on platform quirks (e.g. liquidation timing, copier behaviour). |
| P26 | Circumventing geographic or technical restrictions; VPN/VPS | [quote removed: 39 words] | S26 | combine, xfa, lfa | The bot must place orders from the trader's own machine, not a VPS or cloud server; a server may only log and analyse. |
| P27 | 2% price-limit proximity | Holding a position within 2% of a product’s price lock limit | S24 | combine, xfa, lfa | The bot must flatten MES before price is within 2% of the CME price limit. |
| P28 | Trading on behalf of others | Trading on behalf of others — including sharing incentives as part of any business arrangement | S24 | combine, xfa, lfa | Only the account holder's own accounts; no managed accounts. |
| P29 | Excessive purchases of Combines or Resets | Excessive purchases of Trading Combines or Resets | S24 | combine | A high-volume buy-and-reset funnel is itself Prohibited Conduct and an FTP trigger; no threshold is published. |
| P30 | Excessive recycling / losing many XFAs (FTP) | Activating and losing many Express Funded Accounts in a short period of time | S34 | combine, xfa | Rapid XFA churn leads to the Slowdown Path (no new Combines, Resets or B2F) or the Corrective Path (all accounts closed, pending payouts denied). |
| P31 | Excessive use of XFAs (professional behavior) | Excessive use of Express Funded Accounts® (XFAs) and trading irresponsibly within them | S25 | xfa | Running the 5-XFA maximum with reckless sizing puts standing at risk. |
| P32 | Multiple MLL hits in one day (RTP trigger) | Multiple accounts hit the Maximum Loss Limit in one day | S31 | combine, xfa | Copier-linked accounts that blow up together on one day can place the trader in RTP (forced DLL, Consistency-only XFAs). |
| P33 | Max position on most trades (RTP trigger) | You max position a majority of your trades | S31 | combine, xfa | The bot should not size at the Maximum Position Size on most trades. |
| P34 | Position-size consistency (Terms risk-management standard) | [quote removed: 35 words] | S04 | combine, xfa, lfa | Sizing should be stable from trade to trade; bursts of outsized trades breach the stated standard. |
| P35 | Unusually large number of orders (Terms) | [quote removed: 41 words] | S04 | combine, xfa, lfa | Purchase rate, not trading orders: the 'orders for the Services' are purchases of Combines, Resets and related services; buy them at a modest rate, since Topstep can suspend further purchases it deems unusually many in a short time (lead fix, ruling RR-4). |
| P36 | Flat by 3:10 PM CT | [quote removed: 19 words] | S04 | combine, xfa, lfa | The bot must be flat before 15:10 CT (or earlier holiday closes); no overnight-into-settlement holds. |
| P37 | Scaling Plan exceedance | [quote removed: 22 words] | S16 | xfa | The bot must cap MES at 10 x the current tier's lots and correct any overage within 10 seconds. |
| P38 | Catch-all discretion | [quote removed: 25 words] | S24 | combine, xfa, lfa | Any strategy can be ruled out after the fact; the simulator should carry a non-zero ruling risk. |
| P39 | Possible responses incl. payout denial | Delay or denial of a Payout request | S24 | combine, xfa, lfa | Payout requests are reviewed against Prohibited Conduct, Terms, Professional Behavior and Prohibited Strategies (S17) and can be denied. |
| P40 | Single profile / one account | [quote removed: 16 words] | S07 | combine, xfa, lfa | All bot accounts must sit under the trader's one profile. |
| P41 | Automated trading conditions | [quote removed: 22 words] | S07 | combine, xfa | Bot malfunctions count like manual errors; no account restorations. |
| P42 | Trade copier lead account | [quote removed: 17 words] | S41 | combine, xfa | If the copier is used, the lead is the smallest account; followers flatten when the lead is liquidated or hits its DLL. |

## 5. UNSOURCED and CONFLICT rules

| ID | Path | Status | Readings (first = value used) | Note |
|---|---|---|---|---|
| R025 | global.dll_cap_requires_dll_at_combine_purchase | CONFLICT | [true, false] | ADDED FIELD. CONFLICT. S17 (payout policy FAQ, also 'the increased cap is only available on new Trading Combine purchases'): DLL must be added at a NEW Combine purchase. S37 (T&C): [quote removed: 29 words] and [quote removed: 18 words] Stricter reading first. |
| R029 | global.combine_consistency_inclusive | CONFLICT | [false, true] | ADDED FIELD. CONFLICT on the boundary only. S07 and S29 say 'below 55%'; S13 says 'must stay at or below 55%' and '55% is a hard line. It is not rounded, and there is no buffer.' Stricter (strict <) first. |
| R058 | global.xfa_min_payout_balance_after_first_required | CONFLICT | [true, false] | ADDED FIELD. CONFLICT. S35 (www, 'Last updated: June 26, 2025'): 'After the first payout, a Minimum Payout Balance must be met for subsequent payouts.' No amount is published anywhere, so the stricter reading cannot be simulated; S38 (www NAF widget) says 'Maintain your balance between payouts'. The help centre (S17, 2026-09-30) states only the $0.01 net-profit rule. Stricter reading first per schema, but it cannot be simulated without an amount; the help-centre reading (False) is the only modelable one. Lead decides. |
| R061 | global.ftp_recycling_threshold | UNSOURCED | [null] | ADDED FIELD. S34 lists 'Excessive Resets and Trading Combine purchases' and 'Activating and losing many Express Funded Accounts in a short period of time' (Slowdown Path; no new Combines, Resets or B2F) and 'Excessive recycling of Trading Combines® or XFAs' (Corrective Path: all accounts closed, pending payouts denied, 1 x 50K account limit). No number is published. |
| R092 | sizes.50K.xfa.scaling_boundary | UNSOURCED | ["lower", "upper"] | Not stated. Image labels share endpoints ('$1,500 - $2,000' and '$2,000 - $3,000'); 'Below $1,500' puts exactly $1,500 in tier 2, while 'Above $2,000' (50K) puts exactly $2,000 in the 3-lot tier. S32 (restricted products) writes thresholds as '$1,500 balance = 2 minis', '$2,000 balance = 3 minis', which suggests a balance exactly at a threshold takes the upper tier. Conservative reading first. |
| R105 | sizes.50K.xfa.payout_count_limit | UNSOURCED | [null] | No XFA payout-count cap found on any fetched page. S19 says call-up does not need 5 payouts ('Do I need 5 payouts to move to Live? No.'). Only reading: no limit. |
| R143 | sizes.100K.xfa.scaling_boundary | UNSOURCED | ["lower", "upper"] | Not stated. Image labels share endpoints ('$1,500 - $2,000' and '$2,000 - $3,000'); 'Below $1,500' puts exactly $1,500 in tier 2, while 'Above $2,000' (50K) puts exactly $2,000 in the 3-lot tier. S32 (restricted products) writes thresholds as '$1,500 balance = 2 minis', '$2,000 balance = 3 minis', which suggests a balance exactly at a threshold takes the upper tier. Conservative reading first. |
| R156 | sizes.100K.xfa.payout_count_limit | UNSOURCED | [null] | No XFA payout-count cap found on any fetched page. S19 says call-up does not need 5 payouts ('Do I need 5 payouts to move to Live? No.'). Only reading: no limit. |
| R196 | sizes.150K.xfa.scaling_boundary | UNSOURCED | ["lower", "upper"] | Not stated. Image labels share endpoints ('$1,500 - $2,000' and '$2,000 - $3,000'); 'Below $1,500' puts exactly $1,500 in tier 2, while 'Above $2,000' (50K) puts exactly $2,000 in the 3-lot tier. S32 (restricted products) writes thresholds as '$1,500 balance = 2 minis', '$2,000 balance = 3 minis', which suggests a balance exactly at a threshold takes the upper tier. Conservative reading first. |
| R209 | sizes.150K.xfa.payout_count_limit | UNSOURCED | [null] | No XFA payout-count cap found on any fetched page. S19 says call-up does not need 5 payouts ('Do I need 5 payouts to move to Live? No.'). Only reading: no limit. |

INFERRED rules (follow from quoted text, see notes): R066 sizes.50K.combine.dll_discount_monthly_usd.standard, R104 sizes.50K.xfa.payout.consistency.net_positive_since_last, R115 sizes.100K.combine.dll_discount_monthly_usd.standard, R155 sizes.100K.xfa.payout.consistency.net_positive_since_last, R166 sizes.150K.combine.dll_discount_monthly_usd.standard, R208 sizes.150K.xfa.payout.consistency.net_positive_since_last.

Superseded wording treated as not a live conflict: Back2Funded window 7 days on the www XFA rules page (S35) vs 30 days on S18, which states the change ('On May 29th, 2026, the Reactivation window increased from 7 days to 30 days!'). XFA MLL-breach timing ('liquidated immediately', S11, vs 'liquidated and closed at the end of the day', S14): both close the XFA.

## 6. Fields added beyond the schema

The lead decides which of these the simulator models.

| ID | Path | Value | Status |
|---|---|---|---|
| R016 | global.callup.can_decline | false | SOURCED |
| R017 | global.callup.start_tradable_frac | 0.2 | SOURCED |
| R018 | global.callup.min_tradable_usd | 10000.0 | SOURCED |
| R019 | global.callup.reserve_increments | 4 | SOURCED |
| R020 | global.callup.lfa_api_allowed | false | SOURCED |
| R021 | global.callup.lfa_trade_copier_allowed | false | SOURCED |
| R022 | global.callup.lfa_close_below_usd | 1000.0 | SOURCED |
| R023 | global.callup.combine_activation_blocked_while_lfa | true | SOURCED |
| R025 | global.dll_cap_requires_dll_at_combine_purchase | true | CONFLICT |
| R026 | global.combine_path_fixed_at_purchase | true | SOURCED |
| R027 | global.payout_path_fixed_at_activation | true | SOURCED |
| R028 | global.dll_fixed_at_purchase | true | SOURCED |
| R029 | global.combine_consistency_inclusive | false | CONFLICT |
| R030 | global.xfa_consistency_inclusive | true | SOURCED |
| R031 | global.trading_day_start_ct | 17:00 | SOURCED |
| R032 | global.flat_by_ct | 15:10 | SOURCED |
| R033 | global.payout_day_lock_ct | 16:00 | SOURCED |
| R034 | global.scaling_updates_next_session_only | true | SOURCED |
| R035 | global.scaling_overage_grace_seconds | 10 | SOURCED |
| R036 | global.micros_per_mini | 10 | SOURCED |
| R037 | global.trade_copier_allowed | true | SOURCED |
| R038 | global.trade_copier_max_buying_power_usd | 750000.0 | SOURCED |
| R039 | global.cross_account_hedging_allowed | false | SOURCED |
| R040 | global.news_flatten_required | false | SOURCED |
| R041 | global.automated_trading_allowed | true | SOURCED |
| R042 | global.vps_allowed | false | SOURCED |
| R043 | global.api_access_monthly_usd | 14.5 | SOURCED |
| R044 | global.payout_fee_usd.ach | 30.0 | SOURCED |
| R045 | global.payout_fee_usd.wire | 30.0 | SOURCED |
| R046 | global.payout_fee_usd.wise | 0.0 | SOURCED |
| R047 | global.payout_fee_usd.aeropay | 0.0 | SOURCED |
| R048 | global.reset_credit_expiry_days | 365 | SOURCED |
| R049 | global.combine_count_limit | null | SOURCED |
| R050 | global.pass_at_xfa_limit | on_hold | SOURCED |
| R051 | global.b2f_eligible_counts_toward_xfa_limit | false | SOURCED |
| R052 | global.b2f_tradable_next_session | true | SOURCED |
| R053 | global.combine_mll_breach_effect | ineligible_until_reset | SOURCED |
| R054 | global.xfa_mll_breach_effect | closed | SOURCED |
| R055 | global.xfa_tradable_after_pass | next_session_after_activation | SOURCED |
| R056 | global.xfa_voluntary_close_payout_frac | 0.5 | SOURCED |
| R057 | global.xfa_voluntary_close_payout_cap_usd | 5000.0 | SOURCED |
| R058 | global.xfa_min_payout_balance_after_first_required | true | CONFLICT |
| R059 | global.rtp_trigger_multiple_mll_same_day | true | SOURCED |
| R060 | global.rtp_forces_dll_and_consistency_xfa | true | SOURCED |
| R061 | global.ftp_recycling_threshold | null | UNSOURCED |
| R073 | sizes.50K.combine.dll_option_usd | 1000.0 | SOURCED |
| R122 | sizes.100K.combine.dll_option_usd | 2000.0 | SOURCED |
| R173 | sizes.150K.combine.dll_option_usd | 3000.0 | SOURCED |

## 7. Differences from rules_provisional.json and from the E.0 / E.12 facts

### Against reports/stage_e19_briefs/rules_provisional.json (values that changed)

| Path | Provisional | Sourced now | Source | Material? |
|---|---|---|---|---|
| sizes.{50K,100K,150K}.combine.consistency.type | best_day_max_frac_of_target | best_day_max_frac_of_profit | S13 | Yes. Pass condition is best day <= 55% of TOTAL profit with total >= target; exceeding raises the target to best day ÷ 0.55 (S13 worked example: $1,800 best day on 50K gives a $3,273 target). There is no buffer: "55% is a hard line." |
| sizes.{50K,100K,150K}.combine.consistency.frac | 0.5 | 0.55 | S13, S07, S29, S38 | Yes (with the type change above). Boundary wording conflicts, see R-rule global.combine_consistency_inclusive. |
| global.callup.type | none | discretionary | S19 | Yes. Risk Team review, case by case, no payout-count or dollar trigger. |
| global.callup.closes_all_xfas | null | true | S20 | Yes. A call-up closes every XFA; it cannot be declined (move to Live or close the XFA). |
| global.callup.xfa_balance_on_callup | unknown | summed eligible XFA balances, capped at the LFA size (excess forfeited); 20% tradable (min $10,000), 80% reserve in 4 x 25% unlocks | S19, S20 | Yes. XFA balances above the LFA size are lost at call-up; only 20% is tradable at once. |
| global.xfa_inactivity_close_days | null | 30 ("may be closed") | S14 | Minor. |

Every other provisional value was confirmed unchanged: prices and reset prices (49/95, 99/149, 199/229), NAF DLL discounts (10/20/30), activation fee 149/0, profit targets (3,000/6,000/9,000), MLL (2,000/3,000/4,500, EOD trailing, Combine floor locks at start, XFA floor locks at $0 and is set to $0 after the first payout), DLL options (1,000/2,000/3,000), Combine max minis (5/10/15), min 2 trading days, scaling tiers for all three sizes, payout rules (5 x $150 days or 3 days at 40%, 50% of balance, caps 2,000/3,000, 3,000/4,000, 5,000/6,000, DLL-doubled caps 4,000/6,000, 6,000/8,000, 10,000/12,000, net positive since last), no payout-count cap, Back2Funded (599/699/829, $50 DLL discount, 2 per XFA, before first payout, 30 days), 5 XFAs, 90% split, $125 minimum, 30-day rebill, rebill adds a Reset Credit, Reset pushes rebill, 2 Resets per day, no Combine time limit, payout day excluded from the next window, DLL cap doubling live. 48 fields were added (section 6). The provisional file listed one prohibited practice; this file lists 42.

### Against reports/stage_e0_topstep_facts.md (F7, F9) and reports/stage_e12_topstep_150k.md

- E.0 F9 payout caps and DLL-doubled caps were a WebFetch paraphrase flagged for re-check. They are now quoted verbatim from the raw page (S17) and match on every size and path. DLL amounts 1,000/2,000/3,000 (S12) and the $10/$20/$30 monthly NAF Combine discount (S06) also match.
- E.0 F9 described the DLL cap doubling as "limited-time". It is still live: the T&C page (S37) says "No end date has been established at this time." New since E.0: the eligibility wording conflicts (DLL at a new Combine purchase only, S17, vs any account with an active DLL, S37).
- E.0 F7 (article 10305426): unchanged (dateModified 2026-06-10T14:02:45Z). The SIM-fill list and the "hundreds or thousands of trades per day, with average durations measured in seconds" sentence are identical.
- E.0 F10 (API): unchanged. Bots are allowed on the Combine and XFA subject to the HFT prohibition (the page itself spells it "highfrequency"). VPS/VPN/remote servers are prohibited for order flow. $29/month, or $14.50 with the Topstep code. No API on Live.
- E.12 (all nine articles): every figure is unchanged. Each article's dateModified is identical to the 2026-10-03 copy, and the scaling image is byte-identical (sha256 55ec76b4...6cbd). The raw HTML bytes differ because of dynamic Intercom markup. E.12's open item "Profit Target for 150K" is now sourced: $9,000 (S13, S38). E.12's open item "Responsible Trading discount on the $149 activation fee" is still unresolved: S06's sentence names "Express Funded Account Activations", but S06's table and S12 list only the NAF Combine and Back2Funded.
- New since E.0 / E.12, and material for a multi-account bot: Prohibited Conduct now lists "Excessive purchases of Trading Combines or Resets" (S24, updated 2026-09-30). The Focused Trader Program (S34) and the Responsible Trading Program (S31; trigger "Multiple accounts hit the Maximum Loss Limit in one day") set churn consequences: forced DLL and Consistency-only XFAs (RTP), or all accounts closed with pending payouts denied (FTP Corrective Path). The Terms (§27) add a position-size-consistency standard and cross-account forfeiture of withdrawals.

## 8. Not found

- Scaling-plan boundary inclusivity: whether a balance exactly at $1,500 / $2,000 / $3,000 / $4,500 takes the lower or the upper tier. Not stated; marked UNSOURCED (hint toward "upper" in S32, quoted in the rule note).
- An XFA payout-count cap: none is published (UNSOURCED, reading: no cap).
- Numeric thresholds for "excessive" Combine, Reset or XFA churn (S24, S34), "high-frequency" (S26), an "unusually large number of orders" (S04 §3), and "hundreds of rapid trades" (S23). None are published; Topstep applies them at its discretion.
- The amount of the "Minimum Payout Balance" for payouts after the first (S35, a www page dated June 26, 2025). Not stated anywhere; the help centre gives only the $0.01 net-profit rule (CONFLICT rule).
- The call-up when the capped cumulative XFA balance is below $10,000: S19 says Topstep "supplements from that same capped amount to meet the $10,000 minimum", which is undefined when the capped amount itself is under $10,000.
- Call-up criteria thresholds (balance, payouts, days): none. The only number is a 2025 statistic: 0.71% of XFA participants were called up (www footer on S37). The same footer gives 16.8% of Combines passed and 33.3% of funded-level participants paid out. These are context, not rules.
- An activation deadline after passing a Combine: none published.
- The Express Funded Account Agreement and the Trading Combine terms and conditions as separate documents: not found as public pages (S15 shows the agreement inside the activation flow, which needs a login). Not fetched.
- Per-contract commissions and fees (article 8284213): outside this brief, not fetched.
- A standalone "What is a Trade Copier?" article: the help links point to a section of the TopstepX article (S41), which was fetched.

