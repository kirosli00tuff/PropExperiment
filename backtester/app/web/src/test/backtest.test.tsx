import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import type { Api } from "../api/client";
import { createMockApi } from "../api/mock";
import { renderApp } from "./utils";

async function toConfirmBox(api: Api) {
  const user = userEvent.setup();
  renderApp(api, "/backtest");
  fireEvent.change(await screen.findByLabelText("Strategy code"), { target: { value: "SPEC = {}" } });
  await user.click(screen.getByRole("button", { name: "Save and read SPEC" }));
  await screen.findByTestId("sha");
  await user.click(screen.getByRole("button", { name: "Check (free, N unchanged)" }));
  await screen.findByText(/ok: 0 problems/);
  fireEvent.change(screen.getByLabelText("Statement"), { target: { value: "demo claim" } });
  fireEvent.change(screen.getByLabelText("Event stance"), { target: { value: "demo stance" } });
  await user.click(await screen.findByRole("button", { name: /Preview the hypothesis/ }));
  await user.click(await screen.findByRole("button", { name: "Commit these files" }));
  await user.click(await screen.findByRole("button", { name: "Commit (no push)" }));
  return user;
}

describe("backtest workspace", () => {
  it("greys closed windows and prints the reason in its own column", async () => {
    const user = userEvent.setup();
    renderApp(createMockApi(), "/backtest");
    fireEvent.change(await screen.findByLabelText("Strategy code"), { target: { value: "SPEC = {}" } });
    await user.click(screen.getByRole("button", { name: "Save and read SPEC" }));
    const closed = await screen.findAllByTestId("window-closed");
    expect(closed).toHaveLength(2);
    for (const row of closed) expect(row).toHaveClass("closed");
    expect(within(closed[0]!).getByText("sealed holdout (demo)")).toBeInTheDocument();
    // a closed row has no checkbox, so it cannot be picked
    expect(within(closed[0]!).queryByRole("checkbox")).not.toBeInTheDocument();
  });

  it("lists a missing range without any control to quote or buy it", async () => {
    const user = userEvent.setup();
    renderApp(createMockApi(), "/backtest");
    fireEvent.change(await screen.findByLabelText("Strategy code"), { target: { value: "SPEC = {}" } });
    await user.click(screen.getByRole("button", { name: "Save and read SPEC" }));
    expect((await screen.findAllByText("not on disk")).length).toBeGreaterThan(0);
    expect(screen.queryByRole("button", { name: /quote|buy|purchase/i })).not.toBeInTheDocument();
  });

  it("shows 'This run counts as trial N a -> b' and sends the exact confirm text and n_expected", async () => {
    const api = createMockApi({ n: 1234 });
    const confirm = vi.spyOn(api, "confirm");
    const user = await toConfirmBox(api);
    expect(await screen.findByTestId("confirm-text")).toHaveTextContent("This run counts as trial N 1234 -> 1235");
    await user.click(screen.getByRole("button", { name: "Confirm and run (N 1234 -> 1235)" }));
    await waitFor(() => expect(confirm).toHaveBeenCalledTimes(1));
    expect(confirm.mock.calls[0]![0]).toMatchObject({ n_expected: 1234, confirm_text: "This run counts as trial N 1234 -> 1235", allow_code_change: false });
    expect(await screen.findByTestId("job-progress")).toBeInTheDocument();
  });

  it("cancel asks first and says a begun trial still counts", async () => {
    const api = createMockApi({ n: 1234, jobPolls: 1000 });
    const cancel = vi.spyOn(api, "cancelJob");
    const user = await toConfirmBox(api);
    await user.click(await screen.findByRole("button", { name: /Confirm and run/ }));
    const box = await screen.findByTestId("job-progress");
    expect(await within(box).findByText(/window 1 of 1/)).toBeInTheDocument();
    await user.click(within(box).getByRole("button", { name: "Cancel" }));
    const dialog = await screen.findByRole("dialog");
    expect(dialog).toHaveTextContent("still counts toward N");
    expect(cancel).not.toHaveBeenCalled();
    await user.click(within(dialog).getByRole("button", { name: "Cancel the run" }));
    await waitFor(() => expect(cancel).toHaveBeenCalledTimes(1));
  });

  it("surfaces a Busy refusal as its reason text", async () => {
    const api = createMockApi({ busy: true });
    const user = userEvent.setup();
    renderApp(api, "/backtest");
    fireEvent.change(await screen.findByLabelText("Strategy code"), { target: { value: "SPEC = {}" } });
    await user.click(screen.getByRole("button", { name: "Save and read SPEC" }));
    await screen.findByTestId("sha");
    await user.click(screen.getByRole("button", { name: "Check (free, N unchanged)" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Another action is running");
  });

  it("locks the run step until a check has passed", async () => {
    renderApp(createMockApi(), "/backtest");
    expect(await screen.findByText(/Locked: save a strategy first/, { selector: ".locked" })).toBeInTheDocument();
  });
});
