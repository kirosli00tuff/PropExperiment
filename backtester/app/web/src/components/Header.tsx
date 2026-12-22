import { useState } from "react";
import { NavLink, useMatch } from "react-router-dom";
import type { Registry } from "../api/types";
import { useApi } from "../lib/context";
import { fmt2 } from "../lib/format";
import { About } from "./About";
import { Dialog } from "./ui";

const dsrText = (v: string | number | null | undefined, d = 2): string =>
  v === null || v === undefined || Number.isNaN(Number(v)) ? "n/a" : fmt2(Number(v), d);

export function openRunCount(r: Registry): number {
  return Array.isArray(r.open_runs) ? r.open_runs.length : r.open_runs;
}

export function Header({ registry, onQuit }: { registry: Registry; onQuit: () => void }) {
  const [about, setAbout] = useState(false);
  const [quit, setQuit] = useState(false);
  const [running, setRunning] = useState<boolean | null>(null);
  const api = useApi();
  const open = useMatch("/runs/:id/*");
  const openId = open?.params.id;
  const openRuns = Array.isArray(registry.open_runs) ? registry.open_runs : [];

  async function askQuit() {
    setRunning(null);
    setQuit(true);
    try {
      const cur = await api.currentJob();
      setRunning(cur.job !== null && cur.job.state === "running");
    } catch {
      setRunning(false);
    }
  }
  return (
    <header className="topbar">
      <strong className="brand">pfb</strong>
      <nav className="nav" aria-label="Main">
        <NavLink to="/backtest" className={({ isActive }) => (isActive ? "on" : "")}>
          Backtest
        </NavLink>
        <NavLink to="/runs" end className={({ isActive }) => (isActive && !openId ? "on" : "")}>
          Runs
        </NavLink>
        {openId ? <span className="on nav-results" aria-current="page">{`Results: ${openId}`}</span> : null}
      </nav>
      <div className="grow" />
      <details className="header-detail">
        <summary>
          <span className="counter" data-testid="header-n" title="Global trial count N, every configuration run on real data">{`N ${registry.n}`}</span>
          <span className="hdr-chip" data-testid="header-dsr" title="Deflated Sharpe benchmark at this N">{`DSR bar ${dsrText(registry.dsr_bar?.bracket)}`}</span>
          <span className="hdr-chip" data-testid="header-open" title="Runs begun and not finished">{`open runs ${openRunCount(registry)}`}</span>
        </summary>
        <div className="header-pop">
          <div>{`Ledger records ${registry.records ?? "n/a"}; N from an upstream ledger ${registry.n_pe ?? "n/a"}, local ${registry.n_local ?? "n/a"}.`}</div>
          <div>{`Upstream ledger in sync: ${registry.pe_in_sync === null || registry.pe_in_sync === undefined ? "unknown" : registry.pe_in_sync ? "yes" : "NO"}${registry.pe_note ? ` (${registry.pe_note})` : ""}`}</div>
          <div>{`SR0 daily ${dsrText(registry.dsr_bar?.sr0_daily, 4)}, annualized ${dsrText(registry.dsr_bar?.sr0_annual)} over ${registry.dsr_bar?.days ?? "n/a"} days.`}</div>
          <div>{openRuns.length ? `Open or crashed: ${openRuns.join(", ")}` : "No open or crashed runs."}</div>
        </div>
      </details>
      <button className="btn" onClick={() => setAbout(true)}>About</button>
      <button className="btn" onClick={() => void askQuit()}>Quit</button>
      {about ? <About onClose={() => setAbout(false)} /> : null}
      {quit ? (
        <Dialog title="Quit pfb?" onClose={() => setQuit(false)}>
          {running ? (
            <p>A run is in progress. Quitting cancels it: a trial that has begun still counts toward N, and the ledger keeps it as open or crashed.</p>
          ) : (
            <p>This stops the local server. Nothing is running.</p>
          )}
          <div className="row end">
            <button className="btn" onClick={() => setQuit(false)}>Stay</button>
            <button
              className="btn primary"
              onClick={() => {
                setQuit(false);
                onQuit();
              }}
            >
              Quit
            </button>
          </div>
        </Dialog>
      ) : null}
    </header>
  );
}
