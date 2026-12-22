import { screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { createMockApi } from "../api/mock";
import { renderApp } from "./utils";

describe("header", () => {
  it("shows N, the DSR bracket and the open runs on every screen", async () => {
    renderApp(createMockApi({ n: 1234 }), "/runs");
    expect(await screen.findByTestId("header-n")).toHaveTextContent("N 1234");
    expect(screen.getByTestId("header-dsr")).toHaveTextContent("DSR bar 1.66");
    expect(screen.getByTestId("header-open")).toHaveTextContent("open runs 2");
  });

  it("shows the same header on the Backtest screen", async () => {
    renderApp(createMockApi({ n: 1234 }), "/backtest");
    expect(await screen.findByTestId("header-n")).toHaveTextContent("N 1234");
  });

  it("shows nothing but a blocking error when the ledger is unreadable", async () => {
    renderApp(createMockApi({ ledgerUnreadable: true }), "/runs");
    expect(await screen.findByRole("alert")).toHaveTextContent("The ledger cannot be read");
    expect(screen.queryByTestId("header-n")).not.toBeInTheDocument();
    expect(screen.queryByRole("navigation", { name: "Main" })).not.toBeInTheDocument();
  });

  it("names the Lightweight Charts credit in the About panel", async () => {
    const { default: userEvent } = await import("@testing-library/user-event");
    renderApp(createMockApi(), "/runs");
    await userEvent.click(await screen.findByRole("button", { name: "About" }));
    expect(screen.getByTestId("lwc-credit")).toHaveTextContent("Copyright (c) 2025 TradingView, Inc.");
    expect(screen.getByRole("link", { name: "https://www.tradingview.com/" })).toHaveAttribute("href", "https://www.tradingview.com/");
  });
});
