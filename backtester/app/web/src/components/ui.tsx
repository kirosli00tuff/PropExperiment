import { useEffect, type ReactNode } from "react";
import { NavLink } from "react-router-dom";
import type { ApiError } from "../api/client";
import { NOT_RECORDED } from "../lib/format";

export function Panel({ title, children, className = "", right }: { title?: string; children: ReactNode; className?: string; right?: ReactNode }) {
  return (
    <section className={`panel ${className}`}>
      {title || right ? (
        <div className="panel-head">
          {title ? <h3>{title}</h3> : <span />}
          {right}
        </div>
      ) : null}
      {children}
    </section>
  );
}

export function ErrorBox({ error, blocking = false }: { error: ApiError | { message: string; code?: string }; blocking?: boolean }) {
  const code = "code" in error && error.code ? error.code : null;
  return (
    <div className={`errorbox${blocking ? " blocking" : ""}`} role="alert">
      {code ? <strong>{code}: </strong> : null}
      {error.message}
    </div>
  );
}

export function Empty({ children }: { children?: ReactNode }) {
  return <p className="muted empty">{children ?? "off or not applicable for this run"}</p>;
}
export function NotRecorded() {
  return <span className="muted">{NOT_RECORDED}</span>;
}

export function Dot({ kind }: { kind: string }) {
  return <i className={`dot ${kind}`} aria-hidden="true" />;
}
export function Pill({ children, tone = "" }: { children: ReactNode; tone?: string }) {
  return <span className={`pill ${tone}`}>{children}</span>;
}

export interface KpiProps {
  label: string;
  value: ReactNode;
  sub?: ReactNode;
  tone?: string;
  testId?: string;
}
export function Kpi({ label, value, sub, tone = "", testId }: KpiProps) {
  return (
    <div className="kpi" data-testid={testId}>
      <div className="label">{label}</div>
      <div className={`value ${tone}`}>{value}</div>
      <div className="sub">{sub ?? " "}</div>
    </div>
  );
}

export function KeyValueTable({ rows, title }: { rows: [string, ReactNode][]; title?: string }) {
  return (
    <div>
      {title ? <div className="h3">{title}</div> : null}
      <table className="tbl kv">
        <tbody>
          {rows.map(([k, v]) => (
            <tr key={k}>
              <td className="muted">{k}</td>
              <td className="num right">{v}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export interface TabDef {
  id: string;
  label: string;
}
export function TabBar({ tabs, base }: { tabs: TabDef[]; base: string }) {
  return (
    <nav className="tabbar" aria-label="Report tabs">
      {tabs.map((t) => (
        <NavLink key={t.id} to={`${base}/${t.id}`} className={({ isActive }) => (isActive ? "on" : "")}>
          {t.label}
        </NavLink>
      ))}
    </nav>
  );
}

export function Dialog({ title, children, onClose }: { title: string; children: ReactNode; onClose: () => void }) {
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);
  return (
    <div className="overlay">
      <div className="dialog" role="dialog" aria-modal="true" aria-label={title}>
        <h2 className="h2">{title}</h2>
        {children}
      </div>
    </div>
  );
}
