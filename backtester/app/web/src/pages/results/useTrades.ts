import { useEffect, useState } from "react";
import type { TradeRow } from "../../api/types";
import { ApiError } from "../../api/client";
import { useApi } from "../../lib/context";

const PAGE = 1000;
const MAX_PAGES = 5;

/** The run's trades for the analysis charts: up to MAX_PAGES pages of 1000, said when it is a part. */
export function useAllTrades(runId: string): { rows: TradeRow[]; total: number; loading: boolean; error: ApiError | null } {
  const api = useApi();
  const [state, setState] = useState<{ rows: TradeRow[]; total: number; loading: boolean; error: ApiError | null }>({ rows: [], total: 0, loading: true, error: null });
  useEffect(() => {
    let stopped = false;
    (async () => {
      try {
        const rows: TradeRow[] = [];
        let total = 0;
        for (let page = 0; page < MAX_PAGES; page++) {
          const doc = await api.trades(runId, page * PAGE, PAGE);
          total = doc.total;
          rows.push(...doc.rows);
          if (rows.length >= total || doc.rows.length === 0) break;
        }
        if (!stopped) setState({ rows, total, loading: false, error: null });
      } catch (e) {
        if (!stopped) setState({ rows: [], total: 0, loading: false, error: e instanceof ApiError ? e : new ApiError("Error", String(e), 0) });
      }
    })();
    return () => {
      stopped = true;
    };
  }, [api, runId]);
  return state;
}
