import { describe, expect, it, vi } from "vitest";
import { ApiError, TOKEN_KEY, captureToken, createClient } from "../api/client";
import { fmtUSD, money, toUnixSeconds } from "../lib/format";

function fakeWindow(hash: string) {
  const store = new Map<string, string>();
  const replaceState = vi.fn();
  return {
    win: {
      location: { hash, pathname: "/", search: "" },
      sessionStorage: { getItem: (k: string) => store.get(k) ?? null, setItem: (k: string, v: string) => void store.set(k, v) },
      history: { replaceState },
    } as unknown as Window,
    store,
    replaceState,
  };
}

describe("client", () => {
  it("moves #token= to sessionStorage and strips the address", () => {
    const { win, store, replaceState } = fakeWindow("#token=abc123example");
    captureToken(win);
    expect(store.get(TOKEN_KEY)).toBe("abc123example");
    expect(replaceState).toHaveBeenCalledWith(null, "", "/");
  });

  it("leaves a route hash alone", () => {
    const { win, store, replaceState } = fakeWindow("#/runs");
    captureToken(win);
    expect(store.size).toBe(0);
    expect(replaceState).not.toHaveBeenCalled();
  });

  it("sends Authorization: Bearer on every call and surfaces a refusal as its reason", async () => {
    const fetchImpl = vi.fn(async (_url: RequestInfo | URL, init?: RequestInit) => {
      void init;
      return new Response(JSON.stringify({ schema: "pfb.result/1", status: "refused", error: { code: "Busy", reason: "BUSY reason text" } }), { status: 423 });
    });
    const api = createClient(fetchImpl as unknown as typeof fetch, () => "tok-example");
    await expect(api.registry()).rejects.toMatchObject({ code: "Busy", message: "BUSY reason text", status: 423 });
    const init = fetchImpl.mock.calls[0]![1]!;
    expect((init.headers as Record<string, string>).Authorization).toBe("Bearer tok-example");
    expect(fetchImpl.mock.calls[0]![0]).toBe("/api/v1/registry");
    await expect(api.registry()).rejects.toBeInstanceOf(ApiError);
  });
});

describe("format", () => {
  it("prints money in dollars with a sign and never -$0", () => {
    expect(fmtUSD(-109196, { decimals: 0 })).toBe("-$1,092");
    expect(fmtUSD(4820, { decimals: 2, sign: true })).toBe("+$48.20");
    expect(fmtUSD(-0.2, { decimals: 0 })).toBe("$0");
    expect(money(null)).toBe("n/a");
  });
  it("reads seconds, milliseconds, nanoseconds and ISO times", () => {
    expect(toUnixSeconds(1_900_000_000)).toBe(1_900_000_000);
    expect(toUnixSeconds(1_900_000_000_000)).toBe(1_900_000_000);
    expect(toUnixSeconds(1_900_000_000_000_000_000)).toBe(1_900_000_000);
    expect(toUnixSeconds("2031-11-03T14:30:00Z")).toBe(Date.parse("2031-11-03T14:30:00Z") / 1000);
  });
});
