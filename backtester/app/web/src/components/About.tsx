import pkg from "../../package.json";
import { useLoad } from "../lib/hooks";
import { useApi, useConfig } from "../lib/context";
import { Dialog } from "./ui";

const LWC_VERSION: string = pkg.dependencies["lightweight-charts"];
const REACT_VERSION: string = pkg.dependencies.react;

export function About({ onClose }: { onClose: () => void }) {
  const api = useApi();
  const { appVersion } = useConfig();
  const health = useLoad(() => api.health(), []);
  return (
    <Dialog title="About pfb" onClose={onClose}>
      <table className="tbl kv">
        <tbody>
          <tr><td className="muted">App</td><td className="num right">{appVersion}</td></tr>
          <tr><td className="muted">Server (pfb)</td><td className="num right">{health.data?.version ?? (health.loading ? "..." : "n/a")}</td></tr>
          <tr><td className="muted">React</td><td className="num right">{REACT_VERSION}</td></tr>
          <tr><td className="muted">Lightweight Charts</td><td className="num right">{LWC_VERSION}</td></tr>
        </tbody>
      </table>
      <div className="caption about-credit" data-testid="lwc-credit">
        <div>TradingView Lightweight Charts&trade;</div>
        <div>
          {"Copyright (c) 2025 TradingView, Inc. "}
          <a href="https://www.tradingview.com/" target="_blank" rel="noreferrer noopener">https://www.tradingview.com/</a>
        </div>
        <div>
          {"Apache License 2.0. "}
          <a href="./THIRD_PARTY_NOTICES.txt" target="_blank" rel="noreferrer noopener">Notices and licence text</a>
        </div>
      </div>
      <div className="row end">
        <button className="btn" onClick={onClose}>Close</button>
      </div>
    </Dialog>
  );
}
