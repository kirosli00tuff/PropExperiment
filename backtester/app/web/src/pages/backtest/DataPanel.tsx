import type { Loaded } from "../../lib/hooks";
import type { WindowsDoc } from "../../api/types";
import { Dot, Empty, ErrorBox, Panel } from "../../components/ui";

export const windowKey = (w: { first: string; last: string | null }): string => `${w.first}|${w.last ?? ""}`;

export function DataPanel({ root, windows, selected, onToggle }: { root: string | null; windows: Loaded<WindowsDoc>; selected: Set<string>; onToggle: (k: string) => void }) {
  return (
    <Panel title="Data">
      {!root ? <p className="muted">Locked: the strategy's SPEC names the root.</p> : null}
      {windows.error ? <ErrorBox error={windows.error} /> : null}
      {windows.data?.catalog_missing ? <Empty>{windows.data.catalog_missing}</Empty> : null}
      {windows.data && !windows.data.catalog_missing ? (
        windows.data.rows.length ? (
          <table className="tbl" aria-label="Windows">
            <thead><tr><th /><th>dates</th><th>status</th><th>reason</th></tr></thead>
            <tbody>
              {windows.data.rows.map((w) => {
                const key = windowKey(w);
                const closed = w.status === "closed" || w.status === "unreadable";
                return (
                  <tr key={key} className={closed ? "closed" : ""} data-testid={closed ? "window-closed" : "window-row"}>
                    <td>{w.status === "open" ? <input type="checkbox" aria-label={`window ${w.first}`} checked={selected.has(key)} onChange={() => onToggle(key)} /> : null}</td>
                    <td className="mono">{`${w.first} to ${w.last ?? "open"}`}</td>
                    <td><Dot kind={w.status === "open" ? "open" : w.status} />{w.status}</td>
                    <td>{w.reason ?? (w.status === "missing" ? "not on disk" : "")}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        ) : <Empty>{`${root}: no open window on disk`}</Empty>
      ) : null}
      <p className="caption">Bars come from the demo store or from your own licensed data. The app never downloads or buys data.</p>
    </Panel>
  );
}
