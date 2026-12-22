import { useState } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { ApiError } from "./api/client";
import { BusyBanner } from "./components/BusyBanner";
import { Header } from "./components/Header";
import { ErrorBox } from "./components/ui";
import { useApi } from "./lib/context";
import { useLoad } from "./lib/hooks";
import { RegistryContext } from "./lib/registry";
import { BacktestPage } from "./pages/BacktestPage";
import { ResultsPage } from "./pages/ResultsPage";
import { RunsPage } from "./pages/RunsPage";

export function App() {
  const api = useApi();
  const registry = useLoad(() => api.registry(), []);
  const [stopped, setStopped] = useState<string | null>(null);

  async function quit() {
    try {
      await api.shutdown();
      setStopped("pfb has stopped. You can close this tab.");
    } catch (e) {
      setStopped(`The server could not be stopped from here: ${e instanceof ApiError ? e.message : String(e)}`);
    }
  }

  if (stopped) return <main className="content"><p className="h2" role="status">{stopped}</p></main>;
  // The ledger is the program's one N: unreadable, nothing else is shown.
  if (registry.error) {
    return (
      <main className="content">
        <h1 className="h2">pfb</h1>
        <ErrorBox error={registry.error} blocking />
        <p className="muted">The ledger or the server could not be read, so no screen is shown. Fix it and reload.</p>
        <button className="btn" onClick={registry.reload}>Reload</button>
      </main>
    );
  }
  if (!registry.data) return <main className="content"><p className="muted" role="status">Reading the ledger...</p></main>;
  return (
    <RegistryContext.Provider value={{ registry: registry.data, reload: registry.reload }}>
      <Header registry={registry.data} onQuit={() => void quit()} />
      <BusyBanner />
      <main className="content">
        <Routes>
          <Route path="/" element={<Navigate to="/backtest" replace />} />
          <Route path="/backtest" element={<BacktestPage />} />
          <Route path="/runs" element={<RunsPage />} />
          <Route path="/runs/:runId" element={<Navigate to="prop" replace />} />
          <Route path="/runs/:runId/:tab" element={<ResultsPage />} />
          <Route path="*" element={<Navigate to="/backtest" replace />} />
        </Routes>
      </main>
    </RegistryContext.Provider>
  );
}
