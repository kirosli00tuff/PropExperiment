import { useEffect, useRef, useState, type ReactNode } from "react";
import { BREACH_COLOURS, BREACH_LABELS, fmtCompact, fmtNum } from "../lib/format";
import { linear, niceTicks } from "../lib/scale";

/** Width of a container, measured; `fallback` where nothing is measurable (tests). */
export function useWidth(fallback = 600): [React.RefObject<HTMLDivElement | null>, number] {
  const ref = useRef<HTMLDivElement | null>(null);
  const [width, setWidth] = useState(fallback);
  useEffect(() => {
    const el = ref.current;
    if (!el || typeof ResizeObserver === "undefined") return;
    const observer = new ResizeObserver(() => {
      if (el.clientWidth > 0) setWidth(el.clientWidth);
    });
    observer.observe(el);
    if (el.clientWidth > 0) setWidth(el.clientWidth);
    return () => observer.disconnect();
  }, []);
  return [ref, width];
}

interface FrameProps {
  title?: string;
  height: number;
  label: string;
  children: (w: number) => ReactNode;
}
function Frame({ title, height, label, children }: FrameProps) {
  const [ref, w] = useWidth();
  return (
    <div ref={ref} className="chart" data-testid="svg-chart">
      <svg width={w} height={height} viewBox={`0 0 ${w} ${height}`} role="img" aria-label={title ?? label}>
        {title ? (
          <text x={8} y={12} className="tick-label strong">
            {title}
          </text>
        ) : null}
        {children(w)}
      </svg>
    </div>
  );
}

function YAxis({ scale, ticks, fmt, x0, x1 }: { scale: (v: number) => number; ticks: number[]; fmt: (v: number) => string; x0: number; x1: number }) {
  return (
    <>
      {ticks.map((t) => (
        <g key={t}>
          <line x1={x0} x2={x1} y1={scale(t)} y2={scale(t)} style={{ stroke: "var(--border)" }} />
          <text x={x0 - 8} y={scale(t)} textAnchor="end" dominantBaseline="middle" className="tick-label num">
            {fmt(t)}
          </text>
        </g>
      ))}
    </>
  );
}

// ---- bar chart, gain/loss coloured. Value labels sit outside bars, in the text colour. ----
export interface BarDatum {
  label: string;
  value: number;
}
export function BarChart({ data, height = 190, title, showValues, labelEvery, valueFmt = fmtCompact }: { data: BarDatum[]; height?: number; title?: string; showValues?: boolean; labelEvery?: number; valueFmt?: (v: number) => string }) {
  return (
    <Frame title={title} height={height} label="bar chart">
      {(w) => {
        const vals = data.map((d) => d.value);
        const lo = Math.min(0, ...vals);
        const hi = Math.max(0, ...vals);
        const m = { l: 56, r: 12, t: (title ? 22 : 10) + (showValues ? 14 : 0), b: 24 + (showValues && lo < 0 ? 14 : 0) };
        const ys = linear(lo, hi, height - m.b, m.t);
        const x0 = m.l;
        const x1 = w - m.r;
        const slot = (x1 - x0) / Math.max(1, data.length);
        const bw = Math.max(2, Math.min(48, slot * 0.7));
        const every = labelEvery ?? Math.max(1, Math.ceil(data.length / 14));
        return (
          <>
            <YAxis scale={ys} ticks={niceTicks(lo, hi, 4)} fmt={valueFmt} x0={x0} x1={x1} />
            {data.map((d, i) => {
              const cx = x0 + slot * (i + 0.5);
              const y = ys(d.value);
              const z = ys(0);
              return (
                <g key={`${d.label}-${i}`}>
                  <rect x={cx - bw / 2} width={bw} y={Math.min(y, z)} height={Math.max(1, Math.abs(z - y))} style={{ fill: d.value >= 0 ? "var(--gain)" : "var(--loss)" }} />
                  {showValues ? (
                    <text x={cx} y={d.value >= 0 ? y - 4 : y + 12} textAnchor="middle" className="tick-label num strong">
                      {valueFmt(d.value)}
                    </text>
                  ) : null}
                  {i % every === 0 ? (
                    <text x={cx} y={height - 10} textAnchor="middle" className="tick-label num">
                      {d.label}
                    </text>
                  ) : null}
                </g>
              );
            })}
            <line x1={x0} x2={x1} y1={ys(0)} y2={ys(0)} style={{ stroke: "var(--muted)" }} />
          </>
        );
      }}
    </Frame>
  );
}

// ---- histogram of trade P&L (counts per bin of cents) ----
export interface HistBin {
  lo: number;
  hi: number;
  count: number;
}
export function binTrades(values: number[], bins = 30): HistBin[] {
  if (!values.length) return [];
  const lo = Math.min(...values);
  const hi = Math.max(...values);
  const width = Math.max(1, Math.ceil((hi - lo + 1) / bins));
  const first = Math.floor(lo / width) * width;
  const count = Math.floor((hi - first) / width) + 1;
  const out: HistBin[] = Array.from({ length: count }, (_, i) => ({ lo: first + i * width, hi: first + (i + 1) * width, count: 0 }));
  for (const v of values) {
    const bin = out[Math.floor((v - first) / width)];
    if (bin) bin.count += 1;
  }
  return out;
}
export function Histogram({ bins, height = 300, title, marker }: { bins: HistBin[]; height?: number; title?: string; marker?: { value: number; label: string } }) {
  return (
    <Frame title={title} height={height} label="histogram">
      {(w) => {
        if (!bins.length) return <text x={8} y={40} className="tick-label">no trades</text>;
        const m = { l: 44, r: 12, t: title ? 22 : 10, b: 28 };
        const lo = bins[0]!.lo;
        const hi = bins[bins.length - 1]!.hi;
        const maxC = Math.max(...bins.map((b) => b.count));
        const xs = linear(lo, hi, m.l, w - m.r);
        const ys = linear(0, maxC, height - m.b, m.t);
        return (
          <>
            <YAxis scale={ys} ticks={niceTicks(0, maxC, 4)} fmt={(v) => fmtNum(v)} x0={m.l} x1={w - m.r} />
            {bins.map((b) => (
              <rect key={b.lo} x={xs(b.lo) + 0.5} width={Math.max(1, xs(b.hi) - xs(b.lo) - 1)} y={ys(b.count)} height={ys(0) - ys(b.count)} style={{ fill: b.hi <= 0 ? "var(--loss)" : "var(--gain)", fillOpacity: 0.85 }} />
            ))}
            {lo < 0 && hi > 0 ? <line x1={xs(0)} x2={xs(0)} y1={m.t} y2={height - m.b} style={{ stroke: "var(--muted)", strokeDasharray: "3 3" }} /> : null}
            <line x1={m.l} x2={w - m.r} y1={height - m.b} y2={height - m.b} style={{ stroke: "var(--muted)" }} />
            {niceTicks(lo, hi, 7).map((t) => (
              <text key={t} x={xs(t)} y={height - m.b + 14} textAnchor="middle" className="tick-label num">
                {fmtCompact(t)}
              </text>
            ))}
            {marker ? (
              <>
                <line x1={xs(marker.value)} x2={xs(marker.value)} y1={m.t} y2={height - m.b} style={{ stroke: "var(--accent)", strokeWidth: 1.5 }} />
                <text x={Math.min(xs(marker.value) + 4, w - 80)} y={m.t + 10} className="tick-label" style={{ fill: "var(--accent)" }}>
                  {marker.label}
                </text>
              </>
            ) : null}
          </>
        );
      }}
    </Frame>
  );
}

// ---- scatter: every point stays inside the plot (padded axes) ----
export interface Point {
  x: number;
  y: number;
  win: boolean;
}
export function Scatter({ points, height = 300, title, xLabel, yLabel }: { points: Point[]; height?: number; title?: string; xLabel: string; yLabel: string }) {
  return (
    <Frame title={title} height={height} label="scatter">
      {(w) => {
        const m = { l: 56, r: 16, t: (title ? 22 : 10) + 6, b: 36 };
        const xmax = Math.max(1, ...points.map((p) => p.x)) * 1.05;
        const ymax = Math.max(1, ...points.map((p) => p.y)) * 1.05;
        const xs = linear(0, xmax, m.l, w - m.r);
        const ys = linear(0, ymax, height - m.b, m.t);
        const d = Math.min(xmax, ymax);
        return (
          <>
            <YAxis scale={ys} ticks={niceTicks(0, ymax, 5)} fmt={(v) => fmtNum(v)} x0={m.l} x1={w - m.r} />
            {niceTicks(0, xmax, 6).map((t) => (
              <g key={t}>
                <line x1={xs(t)} x2={xs(t)} y1={m.t} y2={height - m.b} style={{ stroke: "var(--border)" }} />
                <text x={xs(t)} y={height - m.b + 14} textAnchor="middle" className="tick-label num">
                  {fmtNum(t)}
                </text>
              </g>
            ))}
            <line x1={xs(0)} y1={ys(0)} x2={xs(d)} y2={ys(d)} style={{ stroke: "var(--muted)", strokeDasharray: "4 4" }} />
            {points.map((p, i) => (
              <circle key={i} cx={xs(p.x)} cy={ys(p.y)} r={3} style={{ fill: p.win ? "var(--gain)" : "var(--loss)", fillOpacity: 0.65 }} />
            ))}
            <text x={(m.l + w - m.r) / 2} y={height - 4} textAnchor="middle" className="tick-label">
              {xLabel}
            </text>
            <text x={12} y={(m.t + height - m.b) / 2} textAnchor="middle" className="tick-label" transform={`rotate(-90 12 ${(m.t + height - m.b) / 2})`}>
              {yLabel}
            </text>
          </>
        );
      }}
    </Frame>
  );
}

// ---- month x year heatmap (value = net in cents, shown in USD) ----
export interface HeatCell {
  year: number;
  month: number;
  value: number;
}
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
export function Heatmap({ cells, height = 190, title, valueFmt = fmtCompact }: { cells: HeatCell[]; height?: number; title?: string; valueFmt?: (v: number) => string }) {
  return (
    <Frame title={title} height={height} label="month by year grid">
      {(w) => {
        const m = { l: 48, r: 8, t: title ? 38 : 22, b: 6 };
        const years = Array.from(new Set(cells.map((c) => c.year))).sort();
        const maxAbs = Math.max(1, ...cells.map((c) => Math.abs(c.value)));
        const cw = (w - m.l - m.r) / 12;
        const ch = Math.min(40, (height - m.t - m.b) / Math.max(1, years.length));
        const by = new Map(cells.map((c) => [`${c.year}-${c.month}`, c.value]));
        return (
          <>
            {MONTHS.map((mn, i) => (
              <text key={mn} x={m.l + cw * (i + 0.5)} y={m.t - 8} textAnchor="middle" className="tick-label">
                {mn}
              </text>
            ))}
            {years.map((y, r) => (
              <g key={y}>
                <text x={m.l - 8} y={m.t + ch * (r + 0.5)} textAnchor="end" dominantBaseline="middle" className="tick-label num">
                  {y}
                </text>
                {Array.from({ length: 12 }, (_, i) => i + 1).map((mo) => {
                  const v = by.get(`${y}-${mo}`);
                  const x = m.l + cw * (mo - 1);
                  const yy = m.t + ch * r;
                  if (v === undefined) return <rect key={mo} x={x + 1} y={yy + 1} width={cw - 2} height={ch - 2} fill="none" style={{ stroke: "var(--border)" }} />;
                  const a = 0.15 + 0.7 * Math.min(1, Math.abs(v) / maxAbs);
                  return (
                    <g key={mo}>
                      <rect x={x + 1} y={yy + 1} width={cw - 2} height={ch - 2} style={{ fill: v >= 0 ? "var(--gain)" : "var(--loss)", fillOpacity: a.toFixed(2) }} />
                      <text x={x + cw / 2} y={yy + ch / 2} textAnchor="middle" dominantBaseline="middle" className="tick-label num strong">
                        {valueFmt(v)}
                      </text>
                    </g>
                  );
                })}
              </g>
            ))}
          </>
        );
      }}
    </Frame>
  );
}

// ---- rule meter: used against a limit; the number is always printed (no colour-only state) ----
export function Meter({ label, used, limit, fmt, warnAt = 0.5, goal = false }: { label: string; used: number; limit: number; fmt: (v: number) => string; warnAt?: number; goal?: boolean }) {
  const ratio = limit ? used / limit : 0;
  // A goal (profit target) is good when filled; a limit is bad when filled.
  const colour = goal ? (ratio >= 1 ? "var(--gain)" : "var(--accent)") : ratio >= 1 ? "var(--loss)" : ratio >= warnAt ? "var(--warn)" : "var(--gain)";
  return (
    <div className="meter" role="group" aria-label={label}>
      <div className="meter-head">
        <strong>{label}</strong>
        <span className="num" style={{ color: colour }}>{`${fmt(used)} / ${fmt(limit)}  ${Math.round(ratio * 100)}%`}</span>
      </div>
      <div className="meter-track">
        <i style={{ width: `${Math.max(1, Math.min(1, ratio) * 100)}%`, background: colour }} />
        {goal ? null : <b style={{ left: `${warnAt * 100}%` }} />}
      </div>
    </div>
  );
}

// ---- breach bar: share of failed evaluations by reason, with a legend (counts printed) ----
export function BreachBar({ ends, width = 300 }: { ends: Record<string, number> | null | undefined; width?: number | string }) {
  const entries = Object.entries(ends ?? {}).filter(([k, v]) => k !== "pass" && v > 0);
  const total = entries.reduce((s, [, v]) => s + v, 0);
  if (!total) return <span className="muted">no failed evaluations recorded</span>;
  return (
    <div style={{ width }}>
      <div className="breach-bar" role="img" aria-label="why evaluations fail">
        {entries.map(([k, v]) => (
          <span key={k} title={`${BREACH_LABELS[k] ?? k}: ${v}`} style={{ width: `${(v / total) * 100}%`, background: BREACH_COLOURS[k] ?? "var(--closed-grey)" }} />
        ))}
      </div>
      <ul className="breach-legend">
        {entries.map(([k, v]) => (
          <li key={k}>
            <i className="dot" style={{ background: BREACH_COLOURS[k] ?? "var(--closed-grey)" }} />
            {BREACH_LABELS[k] ?? k}
            <span className="num">{` ${v} (${Math.round((v / total) * 100)}%)`}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

// ---- line chart (rolling Sharpe): index-based x, labelled by dates at both ends ----
export interface LineSeriesData {
  name: string;
  colour: string;
  values: (number | null)[];
}
export function LineChart({ series, labels, height = 190, title }: { series: LineSeriesData[]; labels: string[]; height?: number; title?: string }) {
  return (
    <Frame title={title} height={height} label="line chart">
      {(w) => {
        const all = series.flatMap((s) => s.values.filter((v): v is number => v !== null));
        if (!all.length) return <text x={8} y={40} className="tick-label">not enough days</text>;
        const lo = Math.min(0, ...all);
        const hi = Math.max(0, ...all);
        const m = { l: 44, r: 12, t: (title ? 22 : 10) + 6, b: 24 };
        const n = labels.length;
        const xs = linear(0, Math.max(1, n - 1), m.l, w - m.r);
        const ys = linear(lo, hi, height - m.b, m.t);
        return (
          <>
            <YAxis scale={ys} ticks={niceTicks(lo, hi, 4)} fmt={(v) => v.toFixed(1)} x0={m.l} x1={w - m.r} />
            {series.map((s) => (
              <path
                key={s.name}
                fill="none"
                style={{ stroke: s.colour, strokeWidth: 1.5 }}
                d={s.values.map((v, i) => (v === null ? "" : `${i && s.values[i - 1] !== null ? "L" : "M"}${xs(i).toFixed(1)},${ys(v).toFixed(1)}`)).join(" ")}
              />
            ))}
            <text x={m.l} y={height - 8} className="tick-label num">{labels[0]}</text>
            <text x={w - m.r} y={height - 8} textAnchor="end" className="tick-label num">{labels[n - 1]}</text>
            {series.map((s, i) => (
              <text key={s.name} x={w - m.r - 4} y={m.t + 4 + i * 14} textAnchor="end" className="tick-label" style={{ fill: s.colour }}>{s.name}</text>
            ))}
          </>
        );
      }}
    </Frame>
  );
}
