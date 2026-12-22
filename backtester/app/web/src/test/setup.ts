import "@testing-library/jest-dom/vitest";
import { cleanup } from "@testing-library/react";
import { afterEach, vi } from "vitest";

// jsdom has no canvas: the charts are stubbed here and covered by the build, not by vitest.
vi.mock("lightweight-charts", () => {
  const series = () => ({ setData: vi.fn(), applyOptions: vi.fn() });
  const chart = () => ({
    addSeries: vi.fn(series),
    panes: vi.fn(() => [{ setStretchFactor: vi.fn() }, { setStretchFactor: vi.fn() }]),
    timeScale: vi.fn(() => ({ fitContent: vi.fn() })),
    remove: vi.fn(),
  });
  return {
    createChart: vi.fn(chart),
    createSeriesMarkers: vi.fn(),
    ColorType: { Solid: "solid" },
    LineSeries: "Line",
    BaselineSeries: "Baseline",
    CandlestickSeries: "Candlestick",
  };
});

afterEach(() => cleanup());
