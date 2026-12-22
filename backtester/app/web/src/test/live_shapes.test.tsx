import { fireEvent, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { createMockApi } from "../api/mock";
import type { Api } from "../api/client";
import { renderApp } from "./utils";

// Shapes the live pfb.api sends: a long float bracket, plan statuses other than "ok",
// the commit answer with its state under commit_state, and the event stance the server requires when events are off.
describe("live API shapes", () => {
  it("prints the DSR bar with two decimals when the server sends a long float", async () => {
    const mock = createMockApi({ n: 473 });
    const api: Api = { ...mock, registry: async () => ({ ...(await mock.registry()), dsr_bar: { bracket: 3.035799949962027 } }) };
    renderApp(api, "/runs");
    expect(await screen.findByTestId("header-dsr")).toHaveTextContent("DSR bar 3.04");
  });

  it("lists sourced plans and asks for an event stance while event costs are off", async () => {
    const user = userEvent.setup();
    renderApp(createMockApi(), "/backtest");
    fireEvent.change(await screen.findByLabelText("Strategy code"), { target: { value: "SPEC = {}" } });
    await user.click(screen.getByRole("button", { name: "Save and read SPEC" }));
    await screen.findByTestId("sha");
    await user.click(screen.getByRole("button", { name: "Check (free, N unchanged)" }));
    await screen.findByText(/ok: 0 problems/);
    expect(await screen.findAllByRole("checkbox", { name: /demo_firm\// })).not.toHaveLength(0);
    fireEvent.change(screen.getByLabelText("Statement"), { target: { value: "demo claim" } });
    expect(screen.getByText(/To fill in: event stance/)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Preview the hypothesis/ })).toBeDisabled();
  });
});
