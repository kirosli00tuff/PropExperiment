import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { createMockApi, demoRunResult } from "../api/mock";
import { money } from "../lib/format";
import { renderApp } from "./utils";

describe("metrics: robustness section", () => {
  it("prints the cost stress table with k = 0 as the run itself", async () => {
    renderApp(createMockApi(), "/runs/trial-demo001/metrics");
    const table = await screen.findByTestId("cost-stress");
    const rows = within(table).getAllByRole("row").slice(1);
    expect(rows.map((r) => within(r).getAllByRole("cell")[0]!.textContent)).toEqual(["0 (the run)", "+1", "+2", "+3"]);
    const runNet = demoRunResult("trial-demo001").net_cents as number;
    const first = within(rows[0]!).getAllByRole("cell");
    expect(first[1]).toHaveTextContent(money(runNet, { decimals: 2, sign: true }));
    expect(first[5]).toHaveTextContent("the run's own");
    // k = 1 is 969 dollars below the run, from the suite
    expect(within(rows[1]!).getAllByRole("cell")[1]).toHaveTextContent(money(runNet - 96900, { decimals: 2, sign: true }));
    expect(within(rows[1]!).getAllByRole("cell")[4]).toHaveTextContent("$1,517.50");
  });

  it("shows the baseline reported mode line, the per-mode table and the histogram with the strategy's net", async () => {
    renderApp(createMockApi(), "/runs/trial-demo001/metrics");
    expect(await screen.findByTestId("baseline-line")).toHaveTextContent("Reported mode (cost_matched): net percentile 0.930, p 0.071; Sharpe percentile 0.910, p 0.084; 1000 draws, seed 20261120.");
    const table = screen.getByRole("table", { name: "Baseline per mode" });
    expect(within(table).getAllByRole("row")).toHaveLength(7);
    expect(screen.getByRole("img", { name: "histogram" })).toBeInTheDocument();
    expect(screen.getByText(/strategy \$/)).toBeInTheDocument();
  });

  it("lists walk-forward folds, spread, positive folds and the anchored and rolling pairs", async () => {
    renderApp(createMockApi(), "/runs/trial-demo001/metrics");
    expect(await screen.findByTestId("wf-line")).toHaveTextContent("5 folds over 520 days; Sharpe spread 0.74 (min -0.60, max 2.00); positive folds 4.");
    expect(within(screen.getByRole("table", { name: "Walk-forward folds" })).getAllByRole("row")).toHaveLength(6);
    expect(screen.getByText("anchored: same-sign share 0.75, mean OOS / IS Sharpe 0.82 over 4 pairs.")).toBeInTheDocument();
    expect(screen.getByText("rolling: same-sign share 0.75, mean OOS / IS Sharpe 0.70 over 4 pairs.")).toBeInTheDocument();
  });

  it("shows the power table with a collapsed detail, sizing rules and Kelly", async () => {
    renderApp(createMockApi(), "/runs/trial-demo001/metrics");
    const power = await screen.findByRole("table", { name: "Power" });
    expect(within(power).getByText("trade_sd_cents").parentElement).toHaveTextContent("$148.00");
    expect(within(power).getByText("min_edge_cents").parentElement).toHaveTextContent("$14.50");
    expect(screen.getByTestId("power-detail")).not.toHaveAttribute("open");
    expect(within(screen.getByRole("table", { name: "Sizing rules" })).getAllByRole("row")).toHaveLength(3);
    const kelly = screen.getByRole("table", { name: "Kelly" });
    expect(within(kelly).getAllByRole("row")).toHaveLength(2); // the null full-Kelly entry is not a row
    expect(screen.getByText("Kelly: descriptive: full Kelly is not advice.")).toBeInTheDocument();
  });

  it("shows the neighbourhood verdict, counts and members with their own net and Sharpe", async () => {
    renderApp(createMockApi(), "/runs/trial-demo001/metrics");
    expect(await screen.findByTestId("nbh-line")).toHaveTextContent("Verdict: plateau, ratio 0.81 (mean neighbour Sharpe / centre Sharpe), 4 same sign, 0 other sign.");
    const table = screen.getByRole("table", { name: "Neighbourhood members" });
    await waitFor(() => expect(within(table).getAllByRole("row")[1]).toHaveTextContent("1.69"));
    const rows = within(table).getAllByRole("row").slice(1);
    expect(rows).toHaveLength(5);
    expect(rows[0]).toHaveTextContent("centre");
    expect(rows[1]).toHaveTextContent("neighbour");
    expect(screen.getByText("N 1230 before, 1234 after the set.")).toBeInTheDocument();
  });

  it("says every part is off when the run has no suite", async () => {
    renderApp(createMockApi({ noSuite: true }), "/runs/trial-demo001/metrics");
    expect(await screen.findByText(/No suite: this run was made without one/)).toBeInTheDocument();
    expect(screen.getAllByText("off or not applicable for this run").length).toBeGreaterThanOrEqual(4); // cost stress falls back to the result contract, so four parts are empty
  });
});

describe("periods: vol tercile", () => {
  it("lists the volatility terciles with days, trades, net and Sharpe", async () => {
    renderApp(createMockApi(), "/runs/trial-demo001/periods");
    const table = await screen.findByTestId("vol-tercile");
    const rows = within(table).getAllByRole("row").slice(1);
    expect(rows.map((r) => within(r).getAllByRole("cell")[0]!.textContent)).toEqual(["low", "mid", "high"]);
    expect(rows[1]).toHaveTextContent("$2,145.00");
  });
});

describe("prop cockpit: prop detail", () => {
  it("has the plans table with p90, cost per attempt, funded EV, breach before first payout, paths, seed and stress ticks", async () => {
    renderApp(createMockApi(), "/runs/trial-demo001/prop");
    const table = await screen.findByTestId("plans-table");
    const headers = within(table).getAllByRole("columnheader").map((h) => h.textContent);
    expect(headers).toEqual(expect.arrayContaining(["p90 days to pass", "cost per attempt", "funded EV", "P(breach before first payout)", "paths", "seed", "stress ticks", "p_pass (SE)", "EV per purchase (SE)"]));
    const first = within(table).getAllByRole("row")[1]!;
    expect(first).toHaveTextContent("0.580 (0.005)");
    expect(first).toHaveTextContent("20261120");
  });

  it("collapses per-plan warnings", async () => {
    renderApp(createMockApi(), "/runs/trial-demo001/prop");
    const summary = await screen.findByText("Warnings: demo_firm/Plan C 100K (2)");
    expect(summary.closest("details")).not.toHaveAttribute("open");
  });

  it("pivots the matrix by firm and plan, and a skipped plan reads not recorded", async () => {
    renderApp(createMockApi(), "/runs/trial-demo001/prop");
    expect(await screen.findByTestId("matrix-meta")).toHaveTextContent("n_paths 10000, seed 20261120, generator block_bootstrap, mean_block 5, stress_ticks 0, n_plans 6, n_ok 5, n_skipped 1");
    const pass = screen.getByTestId("pivot-p_pass");
    expect(within(pass).getAllByRole("columnheader").map((h) => h.textContent)).toEqual(["firm", "Plan A 50K", "Plan B 75K", "Plan C 100K"]);
    const rows = within(pass).getAllByRole("row").slice(1);
    expect(rows.map((r) => within(r).getAllByRole("cell")[0]!.textContent)).toEqual(["demo_firm", "demo_firm_two"]);
    expect(within(rows[0]!).getAllByRole("cell")[1]).toHaveTextContent("58.0%");
    expect(within(rows[1]!).getAllByRole("cell")[1]).toHaveTextContent("54.0%");
    expect(within(rows[1]!).getAllByRole("cell")[3]).toHaveTextContent("not recorded");
    const ev = screen.getByTestId("pivot-ev");
    expect(within(within(ev).getAllByRole("row")[1]!).getAllByRole("cell")[1]).toHaveTextContent("+$48");
  });

  it("says the matrix is off when the run has none", async () => {
    renderApp(createMockApi({ noSuite: true }), "/runs/trial-demo001/prop");
    expect(await screen.findByText(/No prop_matrix.json for this run/)).toBeInTheDocument();
  });
});

describe("results run switcher", () => {
  it("lists ledger runs in the headline strip and opens the chosen one on the same tab", async () => {
    const user = userEvent.setup();
    renderApp(createMockApi(), "/runs/trial-demo001/metrics");
    const select = await screen.findByRole("combobox", { name: "Switch run" });
    expect(within(select).getAllByRole("option").length).toBe(31); // 30 ledger runs plus the open one
    await user.selectOptions(select, "trial-demo030");
    expect(await screen.findByText("Results: trial-demo030")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Metrics" })).toHaveClass("on");
  });
});

describe("global busy banner", () => {
  it("shows when GET /health says busy", async () => {
    renderApp(createMockApi({ busy: true }), "/runs");
    expect(await screen.findByTestId("busy-banner")).toHaveTextContent("Another action is running");
  });

  it("is absent when nothing runs", async () => {
    renderApp(createMockApi(), "/runs");
    await screen.findByRole("table", { name: "Runs" });
    expect(screen.queryByTestId("busy-banner")).not.toBeInTheDocument();
  });
});

describe("backtest [power] source line", () => {
  it("prints trades, days, sd, skew and kurtosis from the check's synthetic run", async () => {
    const user = userEvent.setup();
    renderApp(createMockApi(), "/backtest");
    fireEvent.change(await screen.findByLabelText("Strategy code"), { target: { value: "SPEC = {}" } });
    await user.click(screen.getByRole("button", { name: "Save and read SPEC" }));
    await screen.findByTestId("sha");
    await user.click(screen.getByRole("button", { name: "Check (free, N unchanged)" }));
    expect(await screen.findByText("[power] from synthetic run synthetic-demo031: 400 trades in 520 days, sd 14800 cents, skew 0.412, kurtosis 3.731.")).toBeInTheDocument();
  });
});
