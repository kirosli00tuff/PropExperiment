# R_math_G5: adversarial mathematics and evidence review of C2_DeepLOB.md and C2_OFI.md

Reviewer: MathReviewer-FableXHigh (group G5), Stage E.28, 2026-10-21. Independent check by a different model
(Fable 5.1) from the opus readers who wrote the two files. Scripts and quote-check tables are in
reports/stage_e28_briefs/work/REV_G5/ (REV_G5_quotecheck.py, REV_G5_derivations.py, quotes_C2_DeepLOB.tsv,
quotes_C2_OFI.tsv). The reviewed files were not edited.

Status: COMPLETE (both files reviewed; 16 findings: 1 BLOCKING, 5 SHOULD FIX, 10 NOTE). Written incrementally. A
first run of this review was cut by a usage limit after writing the two scripts and the quote tables but before this
file; this run resumed from them and re-ran the derivation script (output in `work/REV_G5/REV_G5_derivations.out`).

## Method

1. Quote check: every double-quoted string of 12+ characters in each reviewed file is extracted and searched in every
   saved source text under pages/<ROOT>/ (the .txt and .raw.txt pdftotext outputs and the .html.txt page dumps) after
   NFKC normalization (ligatures), dash and quote unification, lower-casing, whitespace collapse, and removal of
   line-break hyphenation. Quotes are split at ellipses and bracketed editorial insertions; a quote matches when every
   fragment of 10+ characters is found. Misses are then inspected by hand (many quoted strings are the readers' own
   hypothesis wordings, not source quotes).
2. Equations and derivations: re-derived by hand and with sympy/numpy in REV_G5_derivations.py; every printed number
   is labelled with the file:line it checks.
3. Worked examples: recomputed from the inputs stated in the text; the readers' own example scripts were run
   read-only where useful.
4. Verdicts: each section's recommendation is compared with the evidence that section cites.

## Quote-check summary (machine pass, before hand inspection)

| File | Quotes checked | Matched | Missed (machine) |
|---|---|---|---|
| C2_DeepLOB.md | 240 | 224 | 16 |
| C2_OFI.md | 197 | 187 | 10 |

Hand inspection of the misses follows in each file's section below.

## File 1: C2_DeepLOB.md (1,108 lines)

### Findings

| ID | Severity | Location | What is wrong | Evidence (re-derivation or source line) | Proposed fix |
|---|---|---|---|---|---|
| MG5-01 | BLOCKING | C2_DeepLOB.md:267-272 (problem 5 of section 2.3); wording also at :167-168 | The file states "[quote removed: 19 words]" and presents TransLOB's listing of the same rows under k = 10, 20, 50 as an inconsistency between papers. The source says the opposite: DeepLOB's Table II (Setup 2) uses k = 10, 20, 50; it is Table I (Setup 1) that uses k = 10, 50, 100. The reader misread the two-column PDF extraction (the raw.txt interleaves both tables' horizon headers). The "inconsistency" does not exist; TransLOB cites DeepLOB consistently. | `pages/C2_DeepLOB/deeplob_zhang2019.txt` lines 479-511 (layout-preserving extraction): left table "Table I / SETUP 1", headers "Prediction Horizon k = 10" (line 483), "k = 50" (496), "k = 100" (505) with DeepLOB rows 77.66, 74.96, 76.58; right table "Table II / SETUP 2", headers "k = 10" (483), "k = 20" (493), "k = 50" (503) with DeepLOB rows "84.47 84.00 84.47 83.40" (491), "74.85 74.06 74.85 72.82" (501), "80.51 80.38 80.51 80.35" (511). raw.txt line 1202-1203: [quote removed: 16 words] TransLOB raw.txt: "DeepLOB [41] 74.85 74.06 74.85 72.82" under "Table 4: Prediction horizon k = 20", which matches DeepLOB's Table II k = 20 row exactly. | Delete problem 5, or replace it with: "[quote removed: 75 words]" At :167-168 write "at k = 10; F1 72.82% and 80.35% at k = 20 and 50". Verdict impact: none; the FI-2010 "skip" rests on problems 1 to 4 and 6. |
| MG5-02 | SHOULD FIX | C2_DeepLOB.md:155-163 (worked example 1.5) and `work/C2_DeepLOB/C2_worked_examples.py` | The text's eq. 4 value (m_- = 28201.125/6 = 4700.1875, l_t = 8.244e-5 = 0.82 bp) is correct under the 1/(k+1) definition the text adopts at :79-81, but the cited script does not reproduce it: `C2_worked_examples.out` prints "m- printed=5640.22500" (the paper's literal (1/k) over k+1 terms, 28201.125/5, which is not a price) and "m- (i=0..k-1)=4700.22500 ... eq4=7.446e-05 (0.745 bp)" (five past mids, excluding p_(t-5)). So the script's eq. 4 figure is 0.745 bp against the text's 0.82 bp. The class labels at alpha = 0.25, 1 and 20 bp are the same under both (up, stationary, stationary), so no conclusion changes. | REV_G5_derivations.py [D:155-157]: m_- (six mids) = 4700.1875, l4 = 8.2444e-05 = 0.824 bp; [D:script .out]: m_- over p_t..p_(t-4) = 4700.2250, l4 = 0.745 bp. Reader's `C2_worked_examples.out` line 2-3 as quoted. | Make the script compute m_- as the mean of the six mids p_(t-5)..p_t (28201.125/6) so its output matches the text, or add to the text: "[quote removed: 22 words]" Drop or label the "m- printed" line, which has no meaning. |
| MG5-03 | SHOULD FIX | C2_DeepLOB.md:510-512 (LOBCAST score definition) | "S the standard deviation of the measured F1 across seeds and horizons" misstates the source. LOBCAST defines A as the average of the differences (claimed F1 minus measured F1) over declared horizons and five seeds, and S as the standard deviation of those differences. Since the claimed F1 varies by horizon, SD(differences) differs from SD(measured F1); a reader recomputing the score from the paper's tables would get a different S. The worked numbers at :518-521 (12.4, 19.4, 26.3, 6.9) are arithmetic back-outs from the printed scores and are correct as such. | `pages/C2_DeepLOB/lobcast_prata2024.txt` lines 366-372: [quote removed: 74 words] REV_G5_derivations.py [D:518-521]: 100-87.6 = 12.4, 78.9-71.4 = 7.5, S = 4.9; 78.9-59.5 = 19.4, 100-73.7 = 26.3, S = 6.9. | Replace with: "[quote removed: 33 words]" |
| MG5-04 | NOTE | C2_DeepLOB.md:446-447 | "both are of order 10^7 parameters, about 100 times DeepLOB": 1 x 10^7 / 60,691 = 165 and 6.3 x 10^7 / 60,691 = 1,040. | Arithmetic. | "about 150 to 1,000 times the paper's DeepLOB". |
| MG5-05 | NOTE | C2_DeepLOB.md:610 and :845 | Internal inconsistency: section 4.3 says Briola et al.'s pT is "about 0.06 to 0.15", the section 8 table says "about 0.05 to 0.15". The source's H10 averages are 0.06 and 0.12 (two small-tick subsets) and 0.10 (large-tick); 0.04 appears at a 0.3 threshold; 0.15 was not found as an average. | `briola_microstructural_guide2024.txt` lines 1745-1747 ("an average pT equal to 0.06 ... an average pT equal to 0.12"), 1928 ("equals 0.10"), 1950 ("the average pT is equal to 0.04"). | Use one range in both places and cite it, e.g. "pT averages of 0.06 to 0.12 at H10 (large-tick 0.10)". |
| MG5-06 | NOTE | C2_DeepLOB.md:864-865 | "Tens of milliseconds is therefore 10 to 100 times slower than a colocated deep-model trader" understates the range implied by the figures the same paragraph cites: 10 to 100 ms against 200 us (Lucchese) is 50 to 500 times; against Dixon's 100 us to 1 ms it is 10 to 1,000 times. "about 10,000 times slower than an FPGA trader" (2 us) is inside its 5,000 to 50,000 range. | REV_G5_derivations.py [D:864-865]. | State the assumed figures: "with 10 to 100 ms against 0.2 to 1 ms, 10 to 500 times slower". |
| MG5-07 | NOTE | C2_DeepLOB.md:360 | Zhang and Zohren's Table 10 gives DeepLOB 105,347 parameters, against the reader's own count of 60,691 for the paper architecture (:120) and LOBCAST's 1.4 x 10^5 (:894). The file explains the LOBCAST figure as the 32-channel PyTorch variant but says nothing about the 105,347, leaving three DeepLOB sizes unreconciled. | `zhang_zohren_multihorizon2021.txt` line 664: "DeepLOB (Zhang et al., 2019a) 96 15 105347". | Add one clause at :360: "(a different implementation from the 60k paper model; see 10.1)". |
| MG5-08 | NOTE | C2_DeepLOB.md:453-454 and :828-829 | The body quotes "we tested on a day of Intel from 2012/06/21 and confronted..." without the footnote marker that the source glues to the date; evidence-table row 27 (:1088) discloses "[footnote marker 10 removed]" but the body does not. Quote is otherwise verbatim. | Machine quote check: fragment missed only because of the marker; row 27 matched. | Add the same bracket in the body, or cite row 27. |
| MG5-09 | NOTE | C2_DeepLOB.md:1027-1028 (reference 16) | "Anonymous authors as listed in arXiv 2501.08822 ... (author names not extracted)". The arXiv paper is not anonymous; the names are on the first page of the saved PDF. | Reader's own statement; see the check below in the file-2 section if resolved. | Extract the author line from `dlqr_bund2025.txt` and cite it. |

Counts: BLOCKING 1, SHOULD FIX 2, NOTE 6.

### Items checked and found correct (so the lead need not re-check them)

- Cost yardstick (:29-37): 1.22/1.25 = 0.976 ticks; 0.25/4700 = 0.532 bp; 0.25/5000 = 0.500 bp; taker-taker 1.976 ticks.
- Eq. 2 to 4 (:77-91): the paper does print m_-(t) = (1/k) sum_(i=0..k) p_(t-i) (raw.txt lines 429-435), so the reader's remark about k+1 terms with a 1/k factor is correct and TLOB eq. 6 (tlob raw.txt 290-292) does use 1/(k+1). Label rule quote verbatim (raw.txt 461-463). The remark at :93-97 that eq. 4 can label "up" while every future mid is below p_t is mathematically right (m_+ > m_- only needs the past mean to be lower).
- Micro-price (:99-103): p_micro = I p_a + (1-I) p_b with I = v_b/(v_a+v_b) is the standard form (Stoikov) and consistent with the paper's "The weight I is called the imbalance" (raw.txt 688).
- Layers and training (:105-114): Adam "epsilon" 1 and learning rate 0.01 (raw.txt 853-854), batch 32, patience 20, "about 60,000 parameters" (raw.txt 844).
- Parameter count (:116-121): independently recomputed, 2,128 + 2,608 + 4,656 + 9,888 + 41,216 + 195 = 60,691; PyTorch LSTM adds 4H = 256 for 60,947; LSTM share 67.9%. Matches the probe (`C2_gpu_probe.out`: params=60947).
- Data scale (:132-135): "134 million", "150,000 events per day per stock" (raw.txt 306); 80 / (5 x 250) = 1/15.6.
- Worked label example (:151-161): all five numbers recomputed (28201.125/6, 23502.875/5, 4.255e-5, 8.244e-5, 0.8 ticks) subject to MG5-02.
- Published results (:167-171): 84.47/83.40, 72.82, 80.35 (deeplob .txt 491, 501, 511); LSE 70.17/63.93/61.52, F1 70.15/63.49/60.65 (560-562); transfer 68.62/63.44/61.46 (565-568).
- Sample size (:193-197, :942-943): n = 2 (3.0 + 0.8416)^2 x 4 / 0.25 = 472.3, ceil 473; x3 = 1,419; delta = 0.25 gives 1,890. The reader used z_beta = 0.8416, not the printed 0.84 (which gives 471.9); harmless.
- Compute (:204-206, :886-892): every figure matches `C2_gpu_probe.out` line by line (4,602/94 MiB; 5,247/577 MiB; 844; 0.87/1.24 ms; 143,907; 2,036/181; 2,092/1,258; 330; 1.23/2.06; 101,940; 5,598/43; 7,725/214; 1,940; 1.27/0.65).
- LOBCAST numbers (:212-213, :327-330, :366, :460-462, :518-521, :535, :894): all in `lobcast_prata2024.txt` Table 2 (lines 385-392) and Table 1 (248-263): DeepLOB 78.9 ± 4.4 / 71.4 ± 5.3 / 87.6 / 59.5 ± 3.0 / 73.7 / 59.5 ± 2.9 / 74.7; TransLOB 87.3 ± 4.0 / 59.4 ± 2.6 / rank 9 / 57.7 / 50.4; BINCTABL 80.1 / 82.6 ± 7.0 / 99.7 / 61.2 / 59.2 / 19.6%; DEEPLOBATT 78.8 ± 3.1 / 67.3 ± 9.0 / 60.1 / 58.9; parameters DeepLOB 1.4e5, TransLOB 1.1e5, BINCTABL 1.1e4; inference 1.31, 2.40, 0.71, 1.73 ms.
- FI-2010 threshold conversion (:241): 0.002 x 4700 = 9.4 points = 37.6 ticks; 40 at 5,000.
- TransLOB equations (:300-312): receptive field 1 + (1+2+4+8+16) = 32; d = 15 = 14 features + 1 time encoding; head width d/C = 5; "feedforward layer of dimension 64", "one K80 GPU on google colab", "150 epochs", F1 91.61 under "Table 6: Prediction horizon k = 100" (translob raw.txt 382, 438, 440, 635-637).
- Zhang-Zohren 2021 (:342-366): attention equations match raw.txt 314-339; Table 11 units 10^-4 with the five main stocks at k = 20 equal to 0.25, 0.35, 0.10, 0.40, 0.22 (range 0.10 to 0.40 as stated; LLOY k = 20 = 0.25 as used at :158); maximum 3.05 present (raw.txt 1491); Table 10: DeepLOB 96 s / 105,347, DeepLOB-Seq 215 s, DeepLOB-Attention 270 s / 177,699, 200 epochs, RTX 2080 (.txt 658-666; raw.txt 957-959); 270/96 = 2.8; Table 8 F1 68.40/67.76/68.09 and 61.10/61.95/62.46 (.txt 610-612, 626-628). Conversions 0.10 bp = 0.19 ticks, 3.05 bp = 5.73, 0.40 bp = 0.75 recomputed.
- HLOB (:379-414): MI definition and D_KL argument standard and correct; worked MI = 0.8 ln 1.6 + 0.2 ln 0.4 = 0.3760 - 0.1833 = 0.1927 nats; averages 0.32 / 0.52 (F1), 0.05 / 0.30 (MCC), 0.05 (pT, small-tick) all at H = 100 (hlob .txt 1206-1223); 959 h 16 m 27 s / 135 = 7.11 GPU-h.
- TLOB (:425-456): eqs. 6, 7, 9 match tlob raw.txt 290-312, 356; Table 8 TSLA 41.39 / 36.48 / 30.82 (.txt 462); Table 7 INTC 2015 60.19, 2012 66.87 (.txt 431-434), so "2012 F1 66.87 against 2015 60.19" is the right assignment; 10^7 x 16 B = 0.16 GB.
- MBO (:484-486): 68.40 / 61.75 / 69.02 and 61.10 / 54.79 / 61.82 (mbo .txt 11077-11112); differences 6.65, 0.62, 0.72 recomputed.
- Briola 2020 (:546-547): classes are quantile-based (q_-1, q_0, q_+1) (briola 2020 .txt 249-250).
- Briola 2024 (:579-614): pT = CT/(PT + TT - CT) is eq. 3 (raw.txt 3692-3698) and is a Jaccard index as stated; Gorodkin MCC form standard; learning rate 6 x 10^-5, 100 epochs, patience 15 (.txt 807, 813); 10/190 = 0.0526; MCC 0.11 and 0.29 at H10, 0.04 at H50 small-tick (.txt 1451, 1475, 1487).
- Lucchese (:627-634): (1/(2k+1)) smoothing with k = 5 and gamma_h = (|Q_h(0.33)| + Q_h(0.66))/2 (lucchese raw.txt 1274, 1292, 1306). MCS description is a fair paraphrase of Hansen-Lunde-Nason.
- Eurodollar (:681-695): micro-price formula verbatim (raw.txt 188-195); 0.1 bps threshold (202, 724); 12 x 0.005 = 0.06 bp; 0.06/0.5 = 12%.
- Dixon toy (:724-729): 0.80 x 0.024 + 0.20 x (-1.976) = -0.376; 0.72 x 0.024 + 0.05 x (-1.976) = -0.0815.
- Break-even (:808-816): h* = (l + c)/(g + l) solved symbolically; 0.988, 0.744, 0.622; 1.488, 0.994, 0.747; 0.675, -0.301, 1.350, 0.374, -0.626 all recomputed.
- Latency horizon (:869): 20 x 0.192 s = 3.8 s, 100 x 0.192 s = 19.2 s.
- Training-time table (:904-908), memory (:912), cloud costs (:924-925, :931-932), configuration count (:958): all recomputed (8.5/33.9/21.2/85.0/5.8/23.0 h; 32 MB and 2.56 GB; $16/$32/$89/$179/$445/$895 and $36/$199/$995; 1,000 h = 6.0 weeks; 3 x 3 x 2 x 5 = 90). Prices 0.89 and 1.79 are in `runpod_pricing.txt` (lines 344, 173); 1.99, 3.99, 0.79 in `lambda_pricing.txt` (190, 178, 196).
- [unverified] marks: present for Kolm et al. (:21, :763-766, :868, :1036-1038, :1105), the Quantitative Finance DOI (:569-570, :1015-1016) and BiN-CTABL (:459, :976). No claim taken from an unread full text was found without a mark.

### Quote check (C2_DeepLOB.md)

Quotes of 12+ characters checked: 240. Machine-matched: 224. Machine misses: 16, all inspected by hand:
13 are the reader's own wordings in quotation marks (hypothesis statements H-C2-*-1 at :186, :356, :440, :488, :601, :731; label paraphrases at :94-95; headings or labels at :497, :523, :524, :765, :799), not source quotes; 1 (:258-259) is the "[quote removed: 17 words]" quote whose second half is interleaved with other column text in the source (raw.txt 392-395 confirm both halves); 2 (:453, :828) are the TLOB Intel quote with the footnote marker removed (MG5-08). Fabricated or misattributed quotes: 0. Quotes checked by hand against the layout-preserving .txt where the raw.txt was garbled (eq. 2, Table II headers): the one misreading is MG5-01, which is a table-structure claim rather than a quote.

### Judgment (C2_DeepLOB.md)

The mathematics is sound: every equation (DeepLOB labels, micro-price, parameter count, TransLOB dilated convolutions and attention, Zhang-Zohren attention weights, HLOB mutual information and KL argument, TLOB label, Briola pT and MCC, Lucchese smoothing and quantile threshold, the break-even hit rate and the two-sample size formula) is correctly stated with symbols defined, and all 30-odd worked numbers recompute to the printed precision. The evidence tables are verbatim against the saved sources with no fabrication. The one blocking item is a misreading of DeepLOB's two FI-2010 result tables that manufactures a cross-paper inconsistency which does not exist (MG5-01); it should be removed, but it does not alter the FI-2010 verdict or any other recommendation. The two should-fix items are a worked-example script that prints a different eq. 4 number from the text (MG5-02) and a misdescribed LOBCAST score definition (MG5-03). The verdict table (section 12) is supported by the evidence each row cites: "maybe" for DeepLOB as a filter after baselines, "skip" for TransLOB (59.4 vs 87.3), Seq2Seq/Attention (68.09 vs 68.40, 2.8x cost), HLOB, TLOB (10^7 params, F1 to chance under a spread threshold), Eurodollar sizing (12% of spread) and FI-2010; "use" for MLP baselines, the LOBCAST protocol, Briola's pT and Dixon's matrix. The overall conclusion (no cost-inclusive evidence of profit at retail latency; accuracy overstates value) follows from the cited sources.

## File 2: C2_OFI.md (1,223 lines)

### Findings

| ID | Severity | Location | What is wrong | Evidence (re-derivation or source line) | Proposed fix |
|---|---|---|---|---|---|
| MG5-10 | SHOULD FIX | C2_OFI.md:239-240 | "[quote removed: 23 words]" The 2,772 is per stock (252 days x 11 windows); across six stocks it is 16,632. The pilot's 84 x 13 = 1,092 windows is 39% of one stock's count or 6.6% of the total; "a tenth" matches neither. No verdict depends on it. | `pages/C2_OFI/xgh2018_mlofi.txt` lines 633-635: "For each stock, this provides us with 252 × 11 = 2772 regression fits." REV_G5_derivations.py [O:239]: 1092/2772 = 0.39, 1092/16632 = 0.066. | "[quote removed: 36 words]" |
| MG5-11 | SHOULD FIX | C2_OFI.md:492 | "About two average price changes" is printed inside quotation marks as Kolm et al.'s words; the saved abstract reads "approximately two average price changes". Meaning preserved, but the rule is verbatim quotes. The evidence table (:1181) and :396 have the verbatim form. | `pages/C2_OFI/ktw2023_ideas.html` meta description: "the effective horizon of stock specific forecasts is approximately two average price changes." | Use the verbatim words or remove the quotation marks at :492. |
| MG5-12 | NOTE | C2_OFI.md:249-256 (worked example 2.5) | The toy says the level-2 ask moved "(5000.50 before event 3, then 5000.75)" but then computes MLOFI^2 = 30 - (-10) = 40 "if level-2 prices did not shift". Under eq. 10 a level-2 ask price rise contributes -q^2(tau_(n-1)) (the whole old level-2 size), not the -10 cancellation term, so the 40 and the fitted 0.46 tick hold only for the no-shift case the text has just contradicted. Hedged, so not misleading on the arithmetic, but internally inconsistent. | XGH eq. 10 (`xgh2018_mlofi.txt` 382-386); 0.02 x 13 + 0.005 x 40 = 0.46 recomputed. | Delete the parenthesis about 5000.75, or add the shift case: "[quote removed: 20 words]". |
| MG5-13 | NOTE | C2_OFI.md:432-433 | "12 months would give about 45" rolling test weeks; on the stated design (4 training + 1 validation weeks before the first test week) it is 52 - 5 = 47. | [O:432]. | "about 47". |
| MG5-14 | NOTE | C2_OFI.md:82-85 | The CKS case-by-case quote is typeset with sub/superscript notation (q^B_n, e_n, q^B_(n-1)); the saved text has the pdftotext form "en = qnB − qn−1 B". The words are verbatim (cks .txt 178-180). | `cks2014_price_impact.txt` 178-180. | Add once: "(sub- and superscripts restored from the PDF extraction)". |
| MG5-15 | NOTE | C2_OFI.md:1060 (verdict table) | "R²_pred = ρ²R²_c bound": section 7.2 derives an equality under three stated assumptions (exact linear CKS relation, AR(1) flow, noise independent of lagged flow), and :712-713 says other sources of predictability can exceed it. Calling it a bound in the verdict table overstates it. | Section 7.2; REV_G5_derivations.py [O:707] confirms R²_pred/(ρ²R²_c) = 1 symbolically. | "R²_pred = ρ²R²_c under the linear AR(1) assumptions of 7.2". |
| MG5-16 | SHOULD FIX | C2_OFI.md:1012 and :548 | "Gould and Bonart (2015 data)" and "these are 2015-era Nasdaq stocks": the paper's sample is the whole of 2014 (the arXiv posting is December 2015). Wrong year; no verdict depends on it. | `pages/C2_OFI/gould_bonart2016_qi.txt` line 403: "of 10 liquid stocks during the entire year of 2014"; line 411: "of the 252 trading days in 2014"; line 465: "LOB activity on Nasdaq during 2014". | "Gould and Bonart (2014 data)" and "2014 Nasdaq stocks". |

Counts: BLOCKING 0, SHOULD FIX 3, NOTE 4.

### Items checked and found correct

- Cost table (:31-37): 1.22/1.25 = 0.976, 1.976 ticks = $2.47, 0.024 ticks = $0.03; ES 3.78/12.50 = 0.3024, 1.3024 ticks = $16.28, 0.6976 ticks = $8.72; `rules/products.py` lines 153-154 do hold ES (0.25, 12.50, 378) and MES (0.25, 1.25, 122).
- CKS (:75-112): the e_n indicator form is the standard CKS definition; the stylized model's two assumptions and Delta P^b = ceil[(L^b - C^b - M^s)/D] are verbatim in substance (cks .txt 210-245, where pdftotext prints the ceiling brackets as "d ... e"); eqs. 2, 3 and the AD_i definition with 1/(2(N(T_i) - N(T_(i-1)) - 1)) match cks .txt 279-292; "273 half-hour subsamples" (543); "35 out of 50" and "λ = 1" (577).
- Worked OFI example (:133-147): e = [+5, +5, +10, -7], OFI = 13, mid 5000.125 to 5000.25 = +0.5 tick, 13/40 = 0.325, 13/200 = 0.065, 2 x 630 = 1,260; Takahashi Table 1: depth 0.63 in thousands, spread mean 0.25 and 99th percentile 0.30, "45 events occur per second" (`emini_ofi_2025.txt` 177-181, 205).
- Sample sizes (:173-176): 2 (1.96 + 0.8416)^2 / 0.04 = 392.4 (393); 1,570 at 0.1 tick; 3 x 393 = 1,179 ("about 1,200"). Memory (:186-187): 45 x 6.5 x 3600 = 1,053,000; x 84 = 88.5 M; x 40 B = 3.5 GB.
- MLOFI (:212-231): eqs. 9-12 match `xgh2018_mlofi.txt` 374-386 case by case; ridge objective standard; 5-fold CV over 50 log-spaced lambda values verbatim.
- CCZ (:302-321, :342-354): eqs. 2-4 match ccz .txt 299-352 including the (1/M) sum of 1/(2 Delta N) depth normalisation and the l1 norm; the PCA derivation (Lagrangian, top eigenvector) is correct and was checked numerically; toy integrated OFI = 0.54; "71.16%", "87.14%", "0.71%" (ccz 577-594); Table 8 column order FPI[1] -0.37, FCI[1] -0.10, FPI^I -0.36, FCI^I -0.10, AR -0.36, CAR -0.10 (1440-1445), so the reader's mapping is right and the "most likely percent" reading is reasonable because the same tables print IS R² as 71.16; Table 11 PnL 0.21, 0.43, 0.23, 0.39, 0.23, 0.40 (1688).
- deepOF (:400-425, :443-447, :471-472, :483-488): per-level flow definitions equal the MLOFI event terms; R²_OS = 1 - MSE_m/MSE_bmk standard; 17 - 5 = 12 test weeks; sqrt(0.02) = 0.141, x sqrt(2/pi) = 0.113, 1.976/0.141 = 14; t = rho sqrt(n) gives n = 900 and 9,000 (exact t for rho = 0.1, n = 900 is 3.01); 88 M x 20 x 4 B = 7.1 GB; $44.5, $89.5, $164.5 at 0.89, 1.79, 3.29 (prices present in `runpod_pricing.html.txt` and `lambda_pricing.html.txt`).
- Queue imbalance (:521-559): eq. 7 and the logistic form standard; I = 0.6 gives 0.769, 0.231, 0.5; (1 + I)/2 = n_b/(n_a + n_b) identity holds; Hanley-McNeil z = 5.51 (AUC 0.55) and 2.19 (AUC 0.52) at 2,000 per class recomputed with Q1 = A/(2 - A), Q2 = 2A²/(1 + A).
- XGBoost (:598-626): eqs. 2, 4, 5, 6 as numbered in Chen and Guestrin; w* = 0.6/4 = 0.15, objective -0.045, 0.2 at lambda = 0. Memory (:675): 84 x 23 x 3600 = 6,955,200 rows, 1.11 GB.
- R² relation (:698-713): R²_pred = rho² R²_c verified symbolically; 0.0065, 0.0016, 0.026; the CKS autocorrelation quote is verbatim (cks .txt 311). Hurdle (:727-732): 0.080, 0.178, 0.357 ticks; 0.357/1.976 = 0.18 ("a sixth").
- Labels (:775-804): taker and maker tradeable returns are correctly specified (f/2 per leg); ceil(1.976) = 2 ticks, 1.024 ticks = $1.28, -4.976 ticks = -$6.22, p = 4.976/6.0 = 82.9%, symmetric 2.976/4.0 = 74.4%.
- Latency evidence (:834-868): AFXZ 14% to 2.5% at 10 ms for INTC at 5 s (afxz .txt 1265-1273), "80%" (196); Stoikov-Waeber Table 1 all twelve values (ssrn .txt 494-498), 0.26/0.32 = 81%; Lehalle-Mounjid, Lucchese and Takahashi quotes verbatim.
- Sniping (:911-937): eqs. 6.1, 6.2 and 6.4 carry the source's labels (bcs .txt 1590-1606; the reader skips 6.3, which is the intermediate the text uses, but 6.4 is stated exactly); net per fill 0.5 - pi J - f/2 and break-even pi = (1 - f)/(2J) solved symbolically: 1.2%, 0.6%, 34.9%, 17.4%; 1/0.012 = 83 ("about 1 in 80"). ABO "a bit more than half a tick" is verbatim (abo .txt 260). Cartea figures 36.5%/40.0%, 89%, 27 ms, 98.9% to 99.5%, 91.0%, 2.33/2.88 ticks (ora_ceba987f .txt 733, 742, 2010-2017, 2065-2066).
- H-SNIPE-1 (:993): sqrt(0.05 x 0.95/400) = 0.0109. Trial counts (:1079): 5 and 11.
- [unverified] marks: present for everything taken from Kolm et al. beyond the abstract (:22, :385-386, :424-425, :462, :1056, :1130), AFXZ Figure 14 (:841), Smales and Fleming (:1036), the crude thesis (:1037), MES event rate and depth (:146, :187), GPU time (:485), journal names (:1155), the CSI 300 author list (:1152).

### Quote check (C2_OFI.md)

Quotes of 12+ characters checked: 197. Machine-matched: 187. Machine misses: 10, all inspected by hand: 5 are the reader's own wordings in quotation marks (:26 definition, :272 and :361 hypothesis statements, :592 example phrase, :1024 summary); 1 is a formula rendering (:530); 1 is the CKS quote with notation typeset (:82, MG5-14, words verbatim); 1 (:907-909, Budish) is verbatim across two sentences joined by "..." and was missed only because of the curly quotes around "snipe" (bcs .txt 252-256); 1 (:1036) is a paper title given as an [unverified] pointer; 1 (:492) is a paraphrase inside quotation marks (MG5-11). Fabricated or misattributed quotes: 0.

### Judgment (C2_OFI.md)

The mathematics is correct throughout: the CKS event-flow definition and stylized-model derivation, the multi-level and integrated OFI definitions (including the depth normalisation and the PCA argument), the XGBoost leaf-weight algebra, the predictive-versus-contemporaneous R² identity, the Hanley-McNeil and two-sample size calculations, the cost-adjusted label algebra and the Budish sniping break-even all re-derive, and every worked number recomputes to the printed precision. The evidence tables are verbatim against the saved files. The three should-fix items are a misstatement of XGH's regression count (per stock, not in total), one paraphrase printed as a quote, and a wrong data year for Gould and Bonart (2014, not 2015); none touches a verdict. The notes are an internally inconsistent toy (level-2 price shift), a 45-versus-47 week count, typeset notation inside a quote, and the word "bound" for what section 7.2 derives as an equality. The verdict table (section 13) follows from the cited evidence: "use" for level-1 and integrated OFI as features, queue imbalance, trade flow as controls, cost-adjusted markout labels, the R² discipline and the two latency/sniping measurements; "skip" for cross-impact (negative out-of-sample R² in CCZ, needs a second contract), deep OFI for now (abstract-only evidence, millisecond horizons, failed retail forward test) and any MES taker strategy (2-tick hurdle against sub-tick forecasts); "maybe" for MLOFI and boosted trees (AFXZ: little gain over LASSO). The Kolm et al. section is correctly built from the abstract and two secondary papers with [unverified] marks where required.

## Overall

| File | BLOCKING | SHOULD FIX | NOTE |
|---|---|---|---|
| C2_DeepLOB.md | 1 (MG5-01) | 2 (MG5-02, MG5-03) | 6 |
| C2_OFI.md | 0 | 3 (MG5-10, MG5-11, MG5-16) | 4 |
| Total | 1 | 5 | 10 |

The one blocking item (MG5-01) is a misread table that invents a cross-paper inconsistency; it should be deleted or corrected but changes no verdict or recommendation in either file. No equation, derivation or worked example in either file is wrong; no quote is fabricated or misattributed; every number entering a verdict was traced to its saved source line or recomputed.

Not finished or not verifiable by this reviewer: (a) the Kolm et al. (2023) full text was not available to the readers or to me, so claims about it are checked only against the saved abstract and the two secondary papers; (b) I did not audit the two log.tsv files for sha256 values or fetch times (outside the brief); I confirmed only that every source file I grepped exists under the stated pages folder and that `ktw2023_ideas.html` and `quantpedia_deepofi.html` have entries in `pages/C2_OFI/log.tsv`; (c) I did not re-run the readers' GPU probe (hardware-dependent); its printed output was compared line by line instead. No WebSearch or fetch was needed: every checked claim had a saved source.

