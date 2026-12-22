import { useRef, useState, type DragEvent } from "react";
import type { Spec, StrategySaved } from "../../api/types";
import { Dialog, ErrorBox, KeyValueTable, Panel } from "../../components/ui";
import { useApi } from "../../lib/context";
import type { Template } from "../../api/types";
import type { ApiError } from "../../api/client";

export function specRows(spec: Spec | null | undefined): [string, string][] {
  if (!spec) return [];
  const rows: [string, string][] = [];
  if (spec.root !== undefined) rows.push(["root", String(spec.root)]);
  if (spec.bar_minutes !== undefined) rows.push(["bar_minutes", String(spec.bar_minutes)]);
  if (spec.session !== undefined) rows.push(["session", String(spec.session)]);
  const c = spec.contracts;
  if (c !== undefined) rows.push(["contracts", Array.isArray(c) ? `${c[0]}-${c[1]}` : typeof c === "object" && c !== null ? `${c.min ?? "?"}-${c.max ?? "?"}` : String(c)]);
  for (const [k, v] of Object.entries(spec.params ?? {})) rows.push([k, typeof v === "object" && v !== null ? JSON.stringify(v) : String(v)]);
  return rows;
}

export function StrategyPanel({ text, setText, onSave, saving, saved, error }: { text: string; setText: (t: string) => void; onSave: (t: string) => void; saving: boolean; saved: StrategySaved | null; error: ApiError | null }) {
  const api = useApi();
  const [over, setOver] = useState(false);
  const [tpl, setTpl] = useState<Template | null>(null);
  const [tplError, setTplError] = useState<ApiError | null>(null);
  const area = useRef<HTMLTextAreaElement | null>(null);
  async function onDrop(e: DragEvent) {
    e.preventDefault();
    setOver(false);
    const file = e.dataTransfer.files[0];
    if (!file) return;
    const body = await file.text();
    setText(body); // a dropped file wins over pasted text: same result
    onSave(body);
  }
  const rows = specRows(saved?.spec);
  return (
    <Panel title="Strategy" right={<button className="btn small" onClick={() => { setTplError(null); api.template().then(setTpl, (e: ApiError) => setTplError(e)); }}>Template</button>}>
      <div
        className={`dropstrip${over ? " over" : ""}`}
        data-testid="dropzone"
        onDragOver={(e) => { e.preventDefault(); setOver(true); }}
        onDragLeave={() => setOver(false)}
        onDrop={(e) => void onDrop(e)}
      >
        Drop a .py file or paste below: same result
      </div>
      <textarea ref={area} className="code-box" aria-label="Strategy code" spellCheck={false} rows={16} value={text} onChange={(e) => setText(e.target.value)} placeholder="SPEC = {...}&#10;def generate(bars, params): ..." />
      <div className="row">
        <button className="btn" disabled={saving || !text.trim()} onClick={() => onSave(text)}>{saving ? "Reading..." : "Save and read SPEC"}</button>
        <span className="caption grow">The file is read, never run.</span>
      </div>
      {error ? <ErrorBox error={error} /> : null}
      {tplError ? <ErrorBox error={tplError} /> : null}
      {tpl ? (
        <Dialog title="Strategy template" onClose={() => setTpl(null)}>
          <pre className="code-box" aria-label="Template text">{tpl.text}</pre>
          <div className="row end">
            <button className="btn" onClick={() => { setText(tpl.text); setTpl(null); }}>Use as my strategy</button>
            <button className="btn" onClick={() => setTpl(null)}>Close</button>
          </div>
        </Dialog>
      ) : null}
      {saved ? <p className="caption num" data-testid="sha">{`sha256 ${saved.sha256.slice(0, 16)}...`}</p> : null}
      {saved ? (
        rows.length ? <KeyValueTable title="SPEC" rows={rows} /> : <p className="muted">No SPEC dict literal could be read from this file.</p>
      ) : null}
    </Panel>
  );
}
