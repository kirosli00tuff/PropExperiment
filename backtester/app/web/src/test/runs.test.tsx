import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { createMockApi } from "../api/mock";
import { renderApp } from "./utils";

describe("runs list", () => {
  it("filters by kind and by strategy text, and a row opens the results", async () => {
    const user = userEvent.setup();
    renderApp(createMockApi(), "/runs");
    const table = await screen.findByRole("table", { name: "Runs" });
    const all = within(table).getAllByRole("row").length - 1;
    expect(all).toBe(30);
    await user.click(screen.getByRole("button", { name: "Trial" }));
    expect(within(screen.getByRole("table", { name: "Runs" })).getAllByRole("row").length - 1).toBe(10);
    await user.type(screen.getByLabelText("Filter by strategy"), "demo_breakout");
    const rows = within(screen.getByRole("table", { name: "Runs" })).getAllByRole("row").slice(1);
    for (const r of rows) expect(r).toHaveTextContent("demo_breakout");
    await user.click(rows[0]!);
    expect(await screen.findByTestId("headline")).toBeInTheDocument();
  });
});
