import type { ReactNode } from "react";

export interface Col<T> {
  key: string;
  label: string;
  num?: boolean;
  cell: (row: T) => ReactNode;
}

/** A plain table of rows; the caller supplies each cell (null cells use NotRecorded there). */
export function DataTable<T>({ rows, cols, label, rowKey, testId }: { rows: T[]; cols: Col<T>[]; label: string; rowKey: (row: T, index: number) => string; testId?: string }) {
  return (
    <div className="tscroll">
      <table className="tbl small" aria-label={label} data-testid={testId}>
        <thead>
          <tr>
            {cols.map((c) => (
              <th key={c.key} className={c.num ? "num" : ""}>{c.label}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={rowKey(r, i)}>
              {cols.map((c) => (
                <td key={c.key} className={c.num ? "num" : ""}>{c.cell(r)}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
