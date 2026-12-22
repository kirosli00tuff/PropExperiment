import { useNavigate } from "react-router-dom";
import { useApi } from "../../lib/context";
import { useLoad } from "../../lib/hooks";

/** A compact select of every ledger run (GET /runs); choosing one opens it on the same tab. */
export function RunSwitcher({ current, tab }: { current: string; tab: string }) {
  const api = useApi();
  const navigate = useNavigate();
  const runs = useLoad(() => api.runs(), []);
  const rows = runs.data?.rows ?? [];
  if (!rows.length) return null;
  const listed = rows.some((r) => r.run_id === current);
  return (
    <label className="switcher">
      <span className="sr-only">Switch run</span>
      <select aria-label="Switch run" value={current} onChange={(e) => navigate(`/runs/${encodeURIComponent(e.target.value)}/${tab}`)}>
        {listed ? null : <option value={current}>{current}</option>}
        {rows.map((r) => (
          <option key={r.run_id} value={r.run_id}>{`${r.run_id} (${r.kind}, ${r.verdict})`}</option>
        ))}
      </select>
    </label>
  );
}
