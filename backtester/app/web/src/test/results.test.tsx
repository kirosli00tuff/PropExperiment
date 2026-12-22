import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { createMockApi } from "../api/mock";
import { renderApp } from "./utils";

describe("results", () => {
  it("opens on the prop cockpit with plan cards and says 'not recorded' for a missing payout count", async () => {
    renderApp(createMockApi(), "/runs/trial-demo001/prop");
    const cards = await screen.findAllByTestId("plan-card");
    expect(cards).toHaveLength(5);
    const first = cards.find((c) => within(c).queryByText("Plan A 50K"))!;
    expect(within(first).getByTestId("payouts")).toHaveTextContent("not recorded");
    expect(within(first).getByText(/95% CI/)).toBeInTheDocument();
    const second = cards.find((c) => within(c).queryByText("Plan B 75K"))!;
    expect(within(second).getByTestId("payouts")).toHaveTextContent("2.36");
    expect(screen.getByTestId("dsr-big")).toHaveTextContent("0.52");
  });

  it("has the eight headline tiles with DSR at N", async () => {
    renderApp(createMockApi(), "/runs/trial-demo001/prop");
    const strip = await screen.findByTestId("headline");
    expect(within(strip).getByTestId("kpi-dsr")).toHaveTextContent("at N 1234");
    expect(strip.querySelectorAll(".kpi")).toHaveLength(8);
    expect(within(strip).getByText("Max drawdown").parentElement).toHaveTextContent("-$1,092");
  });

  it("orders the tabs as Prop cockpit, Metrics, Periods, Trades analysis, List of trades, Assumptions", async () => {
    renderApp(createMockApi(), "/runs/trial-demo001/metrics");
    const nav = await screen.findByRole("navigation", { name: "Report tabs" });
    expect(within(nav).getAllByRole("link").map((a) => a.textContent)).toEqual(["Prop cockpit", "Metrics", "Periods", "Trades analysis", "List of trades", "Assumptions"]);
  });

  it("pages the list of trades 25 at a time", async () => {
    const user = userEvent.setup();
    renderApp(createMockApi(), "/runs/trial-demo001/list");
    expect(await screen.findByTestId("pager-text")).toHaveTextContent("1-25 of 400");
    expect(screen.getAllByRole("row", { name: /^trade / })).toHaveLength(25);
    await user.click(screen.getByRole("button", { name: "Next" }));
    expect(await screen.findByText("26-50 of 400")).toBeInTheDocument();
    expect(screen.getByRole("row", { name: "trade 26" })).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Previous" }));
    expect(await screen.findByText("1-25 of 400")).toBeInTheDocument();
  });

  it("clicking a trade row switches to the price chart around that trade", async () => {
    const user = userEvent.setup();
    const api = createMockApi();
    renderApp(api, "/runs/trial-demo001/list");
    await user.click(await screen.findByRole("row", { name: "trade 3" }));
    expect(await screen.findByTestId("price-chart")).toBeInTheDocument();
    expect(await screen.findByText(/Showing around trade #3/)).toBeInTheDocument();
  });

  it("shows the refusal reason when the price chart is closed", async () => {
    const user = userEvent.setup();
    renderApp(createMockApi({ barsClosed: true }), "/runs/trial-demo001/prop");
    await user.click(await screen.findByRole("button", { name: "Price" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Price chart not available: The run's window is closed (sealed holdout)");
  });

  it("reads streaks and by-month from the analysis endpoint", async () => {
    renderApp(createMockApi(), "/runs/trial-demo001/trades");
    expect(await screen.findByText(/Longest win 8, longest loss 8, now 2 losses/)).toBeInTheDocument();
  });

  it("says a part is off when there are no prop plans", async () => {
    renderApp(createMockApi({ noProp: true }), "/runs/trial-demo001/prop");
    expect(await screen.findByText(/Prop plans are off or not applicable/)).toBeInTheDocument();
  });
});
