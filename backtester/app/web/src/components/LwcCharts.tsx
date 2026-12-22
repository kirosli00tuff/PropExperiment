import {
  BaselineSeries,
  CandlestickSeries,
  ColorType,
  LineSeries,
  createChart,
  createSeriesMarkers,
  type ChartOptions,
  type DeepPartial,
  type IChartApi,
  type SeriesMarker,
  type Time,
  type UTCTimestamp,
} from "lightweight-charts";
import { useEffect, useRef } from "react";
import type { Bar, EquityPoint, Fill } from "../api/types";
import { fmtCompact } from "../lib/format";

const COLOURS = {
  bg: "#161A20",
  text: "#8A9099",
  grid: "#272D36",
  gain: "#3FB950",
  loss: "#F85149",
  accent: "#4C9AFF",
};

function baseOptions(): DeepPartial<ChartOptions> {
  return {
    autoSize: true,
    layout: { background: { type: ColorType.Solid, color: COLOURS.bg }, textColor: COLOURS.text, fontFamily: "system-ui, sans-serif", fontSize: 11, panes: { separatorColor: COLOURS.grid, separatorHoverColor: COLOURS.grid, enableResize: false } },
    grid: { vertLines: { color: COLOURS.grid }, horzLines: { color: COLOURS.grid } },
    rightPriceScale: { borderColor: COLOURS.grid, scaleMargins: { top: 0.12, bottom: 0.12 } },
    timeScale: { borderColor: COLOURS.grid, timeVisible: false },
    crosshair: { mode: 1 },
  };
}

/** Equity (line, USD) over a drawdown pane (shown negative, in the loss colour). Margins keep troughs inside. */
export function EquityChart({ points, height = 340 }: { points: EquityPoint[]; height?: number }) {
  const host = useRef<HTMLDivElement | null>(null);
  useEffect(() => {
    const el = host.current;
    if (!el || points.length === 0) return;
    const chart: IChartApi = createChart(el, baseOptions());
    const last = points[points.length - 1]!.equity_cents;
    const usd = { type: "custom" as const, formatter: (p: number) => fmtCompact(p), minMove: 1 };
    const equity = chart.addSeries(LineSeries, { color: last >= 0 ? COLOURS.gain : COLOURS.loss, lineWidth: 2, priceFormat: usd, title: "equity" }, 0);
    equity.setData(points.map((p) => ({ time: p.trade_date as Time, value: p.equity_cents })));
    const drawdown = chart.addSeries(
      BaselineSeries,
      {
        baseValue: { type: "price", price: 0 },
        topLineColor: COLOURS.loss,
        topFillColor1: "rgba(248,81,73,0.3)",
        topFillColor2: "rgba(248,81,73,0.05)",
        bottomLineColor: COLOURS.loss,
        bottomFillColor1: "rgba(248,81,73,0.05)",
        bottomFillColor2: "rgba(248,81,73,0.35)",
        lineWidth: 1,
        priceFormat: usd,
        title: "drawdown",
      },
      1,
    );
    drawdown.setData(points.map((p) => ({ time: p.trade_date as Time, value: -Math.abs(p.drawdown_cents) })));
    const panes = chart.panes();
    panes[0]?.setStretchFactor(3);
    panes[1]?.setStretchFactor(1.2);
    chart.timeScale().fitContent();
    return () => chart.remove();
  }, [points]);
  return <div ref={host} className="lwc" style={{ height }} data-testid="equity-chart" />;
}

function snap(bars: Bar[], t: number): number | null {
  if (!bars.length) return null;
  let lo = 0;
  let hi = bars.length - 1;
  if (t < bars[0]!.t) return bars[0]!.t;
  while (lo < hi) {
    const mid = (lo + hi + 1) >> 1;
    if (bars[mid]!.t <= t) lo = mid;
    else hi = mid - 1;
  }
  return bars[lo]!.t;
}

export function fillMarkers(bars: Bar[], fills: Fill[]): SeriesMarker<Time>[] {
  const out: SeriesMarker<Time>[] = [];
  for (const f of fills) {
    const t = snap(bars, f.t);
    if (t === null) continue;
    const long = f.side === "long";
    if (f.kind === "entry") {
      out.push({ time: t as UTCTimestamp, position: long ? "belowBar" : "aboveBar", color: COLOURS.accent, shape: long ? "arrowUp" : "arrowDown", text: `${long ? "L" : "S"} #${f.trade_index + 1}` });
    } else {
      const win = (f.net_cents ?? 0) > 0;
      out.push({ time: t as UTCTimestamp, position: "inBar", color: win ? COLOURS.gain : COLOURS.loss, shape: "circle", text: "exit" });
    }
  }
  return out.sort((a, b) => (a.time as number) - (b.time as number));
}

/** Candles (price in decimal from int ticks) with entry and exit markers. */
export function PriceChart({ bars, fills, tickSize, height = 300 }: { bars: Bar[]; fills: Fill[]; tickSize: number; height?: number }) {
  const host = useRef<HTMLDivElement | null>(null);
  useEffect(() => {
    const el = host.current;
    if (!el || bars.length === 0) return;
    const chart = createChart(el, { ...baseOptions(), timeScale: { borderColor: COLOURS.grid, timeVisible: true, secondsVisible: false } });
    const series = chart.addSeries(CandlestickSeries, {
      upColor: COLOURS.gain,
      downColor: COLOURS.loss,
      borderVisible: false,
      wickUpColor: COLOURS.gain,
      wickDownColor: COLOURS.loss,
      priceFormat: { type: "price", precision: 2, minMove: tickSize },
    });
    series.setData(bars.map((b) => ({ time: b.t as UTCTimestamp, open: b.o * tickSize, high: b.h * tickSize, low: b.l * tickSize, close: b.c * tickSize })));
    createSeriesMarkers(series, fillMarkers(bars, fills));
    chart.timeScale().fitContent();
    return () => chart.remove();
  }, [bars, fills, tickSize]);
  return <div ref={host} className="lwc" style={{ height }} data-testid="price-chart" />;
}
