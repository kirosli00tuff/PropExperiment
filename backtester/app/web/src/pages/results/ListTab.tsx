import { useState } from "react";
import type { TradeRow } from "../../api/types";
import { Empty, ErrorBox, Panel } from "../../components/ui";
import { useApi } from "../../lib/context";
import { money, signClass, timeUtc } from "../../lib/format";
import { useLoad } from "../../lib/hooks";

export const PAGE_SIZE = 25;

export function ListTab({ runId, onPick }: { runId: string; onPick: (t: TradeRow, index: number) => void }) {
  const api = useApi();
  const [page, setPage] = useState(0);
  const doc = useLoad(() => api.trades(runId, page * PAGE_SIZE, PAGE_SIZE), [runId, page]);
  if (doc.error) return <ErrorBox error={doc.error} />;
  if (!doc.data) return <p className="muted" role="status">Loading trades...</p>;
  const { total, rows } = doc.data;
  if (!total) return <Empty>No trades in this run.</Empty>;
  const from = page * PAGE_SIZE + 1;
  const to = page * PAGE_SIZE + rows.length;
  const last = Math.ceil(total / PAGE_SIZE) - 1;
  return (
    <Panel>
      <table className="tbl" aria-label="List of trades">
        <thead>
          <tr>
            <th className="num">#</th><th>date</th><th>entry</th><th>side</th><th className="num">qty</th><th className="num">entry (ticks)</th><th className="num">exit (ticks)</th>
            <th className="num">P&amp;L</th><th className="num">fees</th><th className="num">slip</th><th className="num">MAE (ticks)</th><th className="num">MFE (ticks)</th><th className="num">bars</th><th>exit</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((t, i) => {
            const index = page * PAGE_SIZE + i;
            return (
              <tr key={index} className="clickable" tabIndex={0} aria-label={`trade ${index + 1}`} onClick={() => onPick(t, index)} onKeyDown={(e) => { if (e.key === "Enter") onPick(t, index); }}>
                <td className="num">{index + 1}</td>
                <td className="mono">{t.trade_date}</td>
                <td className="mono">{timeUtc(t.entry_ts)}</td>
                <td>{t.side}</td>
                <td className="num">{t.contracts}</td>
                <td className="num">{t.entry_price}</td>
                <td className="num">{t.exit_price}</td>
                <td className={`num ${signClass(t.net_cents)}`}>{money(t.net_cents, { decimals: 2, sign: true })}</td>
                <td className="num">{money(t.commission_cents, { decimals: 2 })}</td>
                <td className="num">{money(t.slippage_cents, { decimals: 2 })}</td>
                <td className="num">{t.mae_ticks ?? "n/a"}</td>
                <td className="num">{t.mfe_ticks ?? "n/a"}</td>
                <td className="num">{t.entry_bar != null && t.exit_bar != null ? t.exit_bar - t.entry_bar : "n/a"}</td>
                <td>{t.exit_reason}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <div className="row pager">
        <span className="caption" data-testid="pager-text">{`${from}-${to} of ${total}`}</span>
        <div className="grow" />
        <button className="btn" disabled={page === 0} onClick={() => setPage((p) => Math.max(0, p - 1))}>Previous</button>
        <button className="btn" disabled={page >= last} onClick={() => setPage((p) => Math.min(last, p + 1))}>Next</button>
      </div>
      <p className="caption">Click a row to see the price chart around that trade.</p>
    </Panel>
  );
}
