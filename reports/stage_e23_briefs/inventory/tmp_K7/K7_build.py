"""K7 inventory builder (InventoryReaderK7). Reads only member module docstrings; writes K7.json and K7.md."""
import ast
import json
from pathlib import Path

REPO = Path("/home/kiros-li/Documents/GitHub/PropExperiment")
OUT = REPO / "reports/stage_e23_briefs/inventory"
FREEZE = "reports/stage_e_k7_member_freeze.json"


def doc(mod):
    return ast.get_docstring(ast.parse((REPO / f"strategy/members/k7/{mod}.py").read_text()))


def bullets(text):
    """Split the docstring into its '- ' bullets (continuation lines joined)."""
    out, cur = [], None
    for line in text.splitlines():
        if line.startswith("- "):
            if cur is not None:
                out.append(cur)
            cur = line[2:].strip()
        elif cur is not None and line.startswith("  "):
            cur += " " + line.strip()
        else:
            if cur is not None:
                out.append(cur)
            cur = None
    if cur is not None:
        out.append(cur)
    return out


def pick(bs, prefix):
    return [b for b in bs if b.startswith(prefix)]


def sub(text, start, end=None):
    text = " ".join(text.split())
    i = text.index(start)
    j = text.index(end, i) if end else len(text)
    return " ".join(text[i:j].split())


CAL = "strategy/members/k7/_calendar.py"
IN_FULL = {"input": "CRYPTO_FULL_SESSIONS (EC-CAL crypto trade dates without early halt and with regular engine F 15:08 CT)",
           "covers_w_ext": False, "covers_w_cf": True, "path": CAL,
           "stated_range": "coverage 2019-05-01..2026-06-19 (_calendar.py docstring; EC_CAL_COVERAGE)"}
IN_DEG = {"input": "VENDOR_DEGRADED (crypto trade dates whose ISO date is a degraded Databento GLBX.MDP3 UTC date)",
          "covers_w_ext": False, "covers_w_cf": True, "path": CAL,
          "stated_range": "same range as CRYPTO_FULL_SESSIONS, 2019-05-01..2026-06-19"}
IN_GCAL = {"input": "crypto group calendar (EC-CAL; trade-date booking, early halts, engine F)",
           "covers_w_ext": False, "covers_w_cf": True, "path": "data/calendars/crypto.py",
           "stated_range": "CALENDAR_COVERAGE = (2019-05-01, 2026-06-19)"}
IN_MBTX = {"input": "MBTX table (MBT last trading days and T_exp = 16:00 Europe/London in CT)",
           "covers_w_ext": False, "covers_w_cf": True, "path": CAL,
           "stated_range": "MBTX_MONTHS 2021-05..2026-06; less 2021-12-30 and 2025-12-24 (R-1b-1); rows before the "
                           "research window are the rule's output, unchecked (E.6_RETURN Task 7: 'all but 2021-12-30 unchecked')"}
IN_UKH = {"input": "England-and-Wales bank holidays (used at generation of MBTX)", "covers_w_ext": "unknown",
          "covers_w_cf": "unknown", "path": "reports/stage_e4c_release_check.json (ec_ew)",
          "stated_range": None}
IN_BARS_NOTE = ("[quote removed: 18 words]"
                "[quote removed: 16 words]"
                "[quote removed: 16 words]")

SCREEN = {"stage": "E.6", "window_dates": "research 2025-04-01..2026-06-17, 265 trade dates after 42 roll-blackout dates and 1 UR-1 date",
          "purpose": "screen", "source": "reports/E.6_RETURN.md, Task 5 (screen table) and Task 6; reports/stage_e6_k7_screen/"}
E12_PORT = {"stage": "E.12", "window_dates": "W_cf MBT path S_X 2024-01-02..2024-02-29 (41 dates)",
            "purpose": "other",
            "source": "[quote removed: 16 words]"
                      "(cp1_ret / cp2_range, cp2_brk / cp3_clv, reports/stage_e11_signal_coverage.md lines 13-16, 40-42) "
                      "[quote removed: 18 words]"
                      "Not a test of this member."}


def e12_own(sig):
    return {"stage": "E.12", "window_dates": "W_cf MBT path S_X 2024-01-02..2024-02-29 (41 dates)", "purpose": "other",
            "source": f"reports/stage_e11_signal_coverage.md lines 66-68 ({sig} on MBT); reports/E.12_RETURN.md lines "
                      "[quote removed: 16 words]"
                      "Not a test of this member."}


NO_CONF = ("[quote removed: 16 words]"
           "[quote removed: 17 words]")

SETTLE = ("data/calendars/crypto.py _D6_NOTE: 'C 15:00 CT matches CME's daily settlement period for Bitcoin futures, "
          "14:59:00-15:00:00 CT, from which MBT's settlement is copied'.")


def row(mid, mod, cp, **kw):
    d = doc(mod)
    bs = bullets(d)
    base = {
        "trigger_id": f"{mid} MBT", "cluster_or_stage": "K7 (Stage E.6)", "member_id": mid,
        "module": f"strategy/members/k7/{mod}.py", "freeze_file": FREEZE, "traded_root": "MBT",
        "vehicle": "MBT (Micro Bitcoin), q_c 1", "w_ext_root": None, "signal_legs": [],
        "tier": "B",
    }
    base.update(kw)
    base["_bullets"] = bs
    base["_doc"] = d
    return base


def build():
    rows = []
    # cp1
    d = doc("cp1"); bs = bullets(d)
    rows.append(dict(
        trigger_id="K7-cp1-01 MBT", cluster_or_stage="K7 (Stage E.6)", member_id="K7-cp1-01",
        module="strategy/members/k7/cp1.py", freeze_file=FREEZE, traded_root="MBT", vehicle="MBT, q_c 1",
        w_ext_root=None, signal_legs=[],
        definition_verbatim=pick(bs, "Signal") + pick(bs, "Both signal") + pick(bs, "Entry"),
        trigger_event="[quote removed: 30 words]",
        decision_time_ct="[quote removed: 19 words]",
        side_rule=sub(d, "buy if", "; that exact"),
        side_kind="momentum", intraday_hold="yes: 14:30 fill to 14:59 open (about 29 min)",
        exit_rule_verbatim=pick(bs, "Exit"),
        expected_events_per_year="[quote removed: 16 words]",
        inputs_needed=[IN_GCAL, IN_FULL | {"input": "[quote removed: 22 words]", "path": "data/calendars/crypto.py; rules/sessions.py", "stated_range": "crypto calendar coverage 2019-05-01..2026-06-19"}],
        stages_read=[SCREEN, E12_PORT],
        verdicts=["[quote removed: 19 words]"],
        settlement_note=SETTLE + "[quote removed: 20 words]",
        exclusion=None))
    # cp2
    d = doc("cp2"); bs = bullets(d)
    rows.append(dict(
        trigger_id="K7-cp2-01 MBT", cluster_or_stage="K7 (Stage E.6)", member_id="K7-cp2-01",
        module="strategy/members/k7/cp2.py", freeze_file=FREEZE, traded_root="MBT", vehicle="MBT, q_c 1",
        w_ext_root=None, signal_legs=[],
        definition_verbatim=pick(bs, "Opening range") + pick(bs, "Buffer") + pick(bs, "Eligible") + pick(bs, "Entry"),
        trigger_event="[quote removed: 20 words]",
        decision_time_ct="[quote removed: 17 words]",
        side_rule=sub(d, "the first eligible bar whose close", "; a market intent"),
        side_kind="momentum", intraday_hold="yes: 75 bars after the fill, or engine F 15:08 if earlier",
        exit_rule_verbatim=pick(bs, "Exit"),
        expected_events_per_year="[quote removed: 20 words]",
        inputs_needed=[IN_GCAL | {"input": "crypto group calendar and frozen tables day_session_ct (O 08:30, C 15:00), engine F 15:08"}],
        stages_read=[SCREEN, E12_PORT],
        verdicts=["[quote removed: 21 words]"],
        settlement_note=SETTLE + "[quote removed: 29 words]",
        exclusion=None))
    # cp3
    d = doc("cp3"); bs = bullets(d)
    rows.append(dict(
        trigger_id="K7-cp3-01 MBT", cluster_or_stage="K7 (Stage E.6)", member_id="K7-cp3-01",
        module="strategy/members/k7/cp3.py", freeze_file=FREEZE, traded_root="MBT", vehicle="MBT, q_c 1",
        w_ext_root=None, signal_legs=[],
        definition_verbatim=pick(bs, "Daily bar") + pick(bs, "Complete day") + pick(bs, "d-1") + pick(bs, "On the bar at O"),
        trigger_event="[quote removed: 16 words]",
        decision_time_ct="[quote removed: 21 words]",
        side_rule=sub(d, "CLV >= 0.8 buys", " The cuts"),
        side_kind="[quote removed: 31 words]",
        intraday_hold="yes: 08:31 fill to 14:59 open",
        exit_rule_verbatim=pick(bs, "Exit"),
        expected_events_per_year="[quote removed: 17 words]",
        inputs_needed=[IN_GCAL | {"input": "[quote removed: 17 words]"}],
        stages_read=[SCREEN, E12_PORT],
        verdicts=["[quote removed: 18 words]"],
        settlement_note=SETTLE + "[quote removed: 19 words]",
        exclusion=None))
    # expiry
    d = doc("expiry"); bs = bullets(d)
    rows.append(dict(
        trigger_id="K7-expiry-01 MBT", cluster_or_stage="K7 (Stage E.6)", member_id="K7-expiry-01",
        module="strategy/members/k7/expiry.py", freeze_file=FREEZE, traded_root="MBT", vehicle="MBT, q_c 1",
        w_ext_root=None, signal_legs=[],
        definition_verbatim=pick(bs, "Event set") + pick(bs, "T_exp") + pick(bs, "Entry"),
        trigger_event="each MBT last trading day (MBTX date) in CRYPTO_FULL_SESSIONS and not VENDOR_DEGRADED",
        decision_time_ct="[quote removed: 17 words]",
        side_rule="Long only.",
        side_kind="calendar", intraday_hold="yes: T_exp - 300 min fill to T_exp - 1 min (about 5 h)",
        exit_rule_verbatim=pick(bs, "Exit"),
        expected_events_per_year="[quote removed: 30 words]",
        inputs_needed=[IN_MBTX, IN_FULL, IN_DEG, IN_UKH],
        stages_read=[SCREEN | {"source": SCREEN["source"] + "; not traded: every MBTX date a roll-blackout date (K7-L-05)"}, e12_own("k7_expiry_mto, k7_expiry_msince")],
        verdicts=["[quote removed: 20 words]"],
        settlement_note=SETTLE + "[quote removed: 25 words]",
        exclusion=None))
    # rev2h
    d = doc("rev2h"); bs = bullets(d)
    rows.append(dict(
        trigger_id="K7-rev2h-01 MBT", cluster_or_stage="K7 (Stage E.6)", member_id="K7-rev2h-01",
        module="strategy/members/k7/rev2h.py", freeze_file=FREEZE, traded_root="MBT", vehicle="MBT, q_c 1",
        w_ext_root=None, signal_legs=[],
        definition_verbatim=pick(bs, "Dates") + pick(bs, "Blocks") + pick(bs, "Decision 10:30") + pick(bs, "Orders"),
        trigger_event="[quote removed: 18 words]",
        decision_time_ct="[quote removed: 16 words]",
        side_rule=sub(d, "target1 =", "; 0 if r1"),
        side_kind="fade", intraday_hold="yes: up to 14:29 bar (final exit fills at 14:30 open)",
        exit_rule_verbatim=pick(bs, "Final exit") + pick(bs, "A position the engine"),
        expected_events_per_year="[quote removed: 26 words]",
        inputs_needed=[IN_FULL, IN_DEG, IN_GCAL],
        stages_read=[SCREEN, e12_own("k7_rev2h_ret")],
        verdicts=["[quote removed: 21 words]"],
        settlement_note=SETTLE + " Both decisions (10:29, 12:29) and the 14:30 exit are before settlement.",
        exclusion=None))
    # montrend
    d = doc("montrend"); bs = bullets(d)
    rows.append(dict(
        trigger_id="K7-montrend-01 MBT", cluster_or_stage="K7 (Stage E.6)", member_id="K7-montrend-01",
        module="strategy/members/k7/montrend.py", freeze_file=FREEZE, traded_root="MBT", vehicle="MBT, q_c 1",
        w_ext_root=None, signal_legs=[],
        definition_verbatim=pick(bs, "Dates") + pick(bs, "Bars read") + pick(bs, "20 decision") + pick(bs, "Signal") + pick(bs, "Flatten") + pick(bs, "Entry"),
        trigger_event="[quote removed: 17 words]",
        decision_time_ct="[quote removed: 24 words]",
        side_rule="[quote removed: 35 words]",
        side_kind="momentum", intraday_hold="[quote removed: 23 words]",
        exit_rule_verbatim=pick(bs, "Final exit") + pick(bs, "A position the engine"),
        expected_events_per_year="[quote removed: 27 words]",
        inputs_needed=[IN_FULL, IN_DEG, IN_GCAL],
        stages_read=[SCREEN, e12_own("k7_montrend_ret")],
        verdicts=["[quote removed: 18 words]"],
        settlement_note=SETTLE + "[quote removed: 24 words]",
        exclusion=None))
    for r in rows:
        r["bars_note"] = IN_BARS_NOTE
        r["confirmation_note"] = NO_CONF
    return rows


SOURCES = [
    "docs/prompts/STAGE_E.23.md not read (worker reads the brief only); reports/stage_e23_briefs/brief_inventory.md (all 71 lines)",
    "reports/stage_e_k7_member_freeze.json (whole file, 3,244 bytes: 6 members, legs, modules)",
    "strategy/members/k7/cp1.py, cp2.py, cp3.py, expiry.py, rev2h.py, montrend.py (module docstrings, via ast)",
    "strategy/members/k7/_event_common.py, _port_common.py, _calendar.py (module docstrings; _calendar.py literal ranges EC_CAL_COVERAGE, MBTX_MONTHS)",
    "data/calendars/crypto.py (lines 1-23 grep, 91-92, 201, 336-348 _D6_NOTE settlement period)",
    "reports/E.6_RETURN.md (grep K7; lines 180-250: Task 5 screen table, Task 6 recomputation, Task 7 reading)",
    "reports/E.7..E.22_RETURN.md, E.1, E.2a, E.2b (grep K7 / MBT / k7_ lines only)",
    "reports/E.12_RETURN.md lines 18-24, 530-540 (MBT S_X 2024-01-02, no Gate 0 row)",
    "reports/E.18_RETURN.md lines 413-417 (MBT listing 2021-05-03)",
    "reports/E.22_RETURN.md lines 18, 281 (MBT S_X 2024-01-02)",
    "reports/stage_e11_signal_coverage.md lines 1-20, 40-42, 66-68 (K7 signals in ML route v2)",
    "reports/stage_e16_overlap.md line 77; reports/stage_e10_design_target.md lines 64, 161-166 (grep K7)",
    "progress.md and docs/STAGES.md (grep K7)",
    "reports/stage_e21_briefs/lead_spec.md, multiday/constants.py, base_rules/common.py (grep settle / MBT / crypto: no MBT settlement time there)",
    "file lists: grep -l for K7 member ids under reports/ and docs/",
]

EXCLUDED = []

NOT_FINISHED = [
    "[quote removed: 23 words]",
    "England-and-Wales bank-holiday range in reports/stage_e4c_release_check.json (ec_ew) not checked; marked unknown.",
    "[quote removed: 23 words]",
]


def main():
    rows = build()
    data = {"assignment": "K7", "rows": rows, "excluded": EXCLUDED, "sources_read": SOURCES, "not_finished": NOT_FINISHED}
    (OUT / "K7.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    md = ["# E.23 P1.1 inventory: K7 (bitcoin, MBT)", "",
          "InventoryReaderK7-OpusHigh, 2026-10-17. Extraction only; no judgment. Full fields in K7.json.", "",
          f"[quote removed: 23 words]", "",
          "[quote removed: 26 words]",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        stages = "; ".join(f"{s['stage']} {s['purpose']}" for s in r["stages_read"])
        md.append("| " + " | ".join([
            r["trigger_id"], r["module"], r["trigger_event"], r["decision_time_ct"], r["side_kind"].split(":")[0],
            r["intraday_hold"], r["expected_events_per_year"], "none (MBT not an ext2010 root; w_ext_root null)",
            "MBT S_X 2024-01-02..2024-02-29 (41 dates)", stages, r["verdicts"][0]]) + " |")
    md += ["", "## Inputs (all rows)", "",
           "- MBT bars: " + IN_BARS_NOTE + ".",
           f"- {IN_GCAL['path']}: {IN_GCAL['stated_range']} (W_ext no, W_cf yes).",
           f"- {CAL} CRYPTO_FULL_SESSIONS and VENDOR_DEGRADED: {IN_FULL['stated_range']} (rev2h, montrend, expiry; W_ext no, W_cf yes).",
           f"- {CAL} MBTX (expiry only): {IN_MBTX['stated_range']}.",
           "- E&W bank holidays for MBTX generation: reports/stage_e4c_release_check.json (ec_ew), range not checked (unknown).",
           "[quote removed: 23 words]",
           "", "## Settlement", "", "- " + SETTLE, "",
           "## Confirmation", "", "- " + NO_CONF, "",
           "## Excluded", "", "- none", "",
           "## Sources read", ""] + [f"- {s}" for s in SOURCES] + ["", "## Not finished", ""] + [f"- {s}" for s in NOT_FINISHED] + [""]
    (OUT / "K7.md").write_text("\n".join(md))
    print(len(rows), "rows written")


if __name__ == "__main__":
    main()
