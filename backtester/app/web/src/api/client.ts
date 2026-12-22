import type {
  AnalysisDoc, BarsDoc, BarsQuery, CommitResult, ConfirmRequest, CurrentJob, EquityDoc, ExportDoc,
  FirmsDoc, Health, Job, PreviewRequest, Preview, PropDoc, Registry, Refusal, RunResult,
  RunsDoc, StrategySaved, SuiteDoc, Template, TradesDoc, WindowsDoc,
} from "./types";

export const API_PREFIX = "/api/v1";
export const TOKEN_KEY = "pfb.token";

/** A refusal or error of the server, surfaced as its reason text. */
export class ApiError extends Error {
  readonly code: string;
  readonly status: number;
  constructor(code: string, reason: string, status: number) {
    super(reason);
    this.name = "ApiError";
    this.code = code;
    this.status = status;
  }
}

export interface Api {
  health(): Promise<Health>;
  registry(): Promise<Registry>;
  firms(): Promise<FirmsDoc>;
  template(): Promise<Template>;
  saveStrategy(text: string): Promise<StrategySaved>;
  check(sha256: string): Promise<{ job_id: string }>;
  windows(root: string): Promise<WindowsDoc>;
  preview(req: PreviewRequest): Promise<Preview>;
  commit(previewId: string): Promise<CommitResult>;
  confirm(req: ConfirmRequest): Promise<{ job_id: string }>;
  job(jobId: string): Promise<Job>;
  currentJob(): Promise<CurrentJob>;
  cancelJob(jobId: string): Promise<{ job_id: string; state: string }>;
  runs(): Promise<RunsDoc>;
  run(runId: string): Promise<RunResult>;
  equity(runId: string): Promise<EquityDoc>;
  suite(runId: string): Promise<SuiteDoc>;
  trades(runId: string, offset: number, limit: number): Promise<TradesDoc>;
  prop(runId: string): Promise<PropDoc>;
  analysis(runId: string): Promise<AnalysisDoc>;
  bars(runId: string, query: BarsQuery): Promise<BarsDoc>;
  exportRun(runId: string): Promise<ExportDoc>;
  shutdown(): Promise<{ ok: boolean }>;
}

/** Takes `#token=<hex>` out of the page address into sessionStorage, then strips the address. */
export function captureToken(win: Window = window): void {
  const hash = win.location.hash;
  const match = /(?:^#|&)token=([^&]+)/.exec(hash);
  if (!match) return;
  try {
    win.sessionStorage.setItem(TOKEN_KEY, decodeURIComponent(match[1] ?? ""));
  } catch {
    // sessionStorage can be blocked; calls then fail with BadToken, which the shell shows.
  }
  win.history.replaceState(null, "", win.location.pathname + win.location.search);
}

export function storedToken(win: Window = window): string | null {
  try {
    return win.sessionStorage.getItem(TOKEN_KEY);
  } catch {
    return null;
  }
}

function isRefusal(body: unknown): body is Refusal {
  if (typeof body !== "object" || body === null) return false;
  const error = (body as { error?: unknown }).error;
  return typeof error === "object" && error !== null && "reason" in error;
}

export function createClient(fetchImpl: typeof fetch = (...a) => fetch(...a), tokenOf: () => string | null = storedToken): Api {
  async function call<T>(method: string, path: string, body?: unknown, query?: Record<string, string | number | undefined>): Promise<T> {
    const params = new URLSearchParams();
    for (const [k, v] of Object.entries(query ?? {})) if (v !== undefined) params.set(k, String(v));
    const qs = params.toString();
    const headers: Record<string, string> = { Accept: "application/json" };
    const token = tokenOf();
    if (token) headers.Authorization = `Bearer ${token}`;
    if (body !== undefined) headers["Content-Type"] = "application/json";
    let response: Response;
    try {
      response = await fetchImpl(`${API_PREFIX}${path}${qs ? `?${qs}` : ""}`, {
        method,
        headers,
        body: body === undefined ? undefined : JSON.stringify(body),
        redirect: "error",
      });
    } catch (e) {
      throw new ApiError("Unreachable", `The pfb server did not answer (${e instanceof Error ? e.message : "network error"}).`, 0);
    }
    const text = await response.text();
    let parsed: unknown = null;
    try {
      parsed = text ? JSON.parse(text) : null;
    } catch {
      parsed = null;
    }
    if (!response.ok) {
      if (isRefusal(parsed)) throw new ApiError(parsed.error.code, parsed.error.reason, response.status);
      throw new ApiError("HttpError", `HTTP ${response.status}`, response.status);
    }
    return parsed as T;
  }
  const id = encodeURIComponent;
  return {
    health: () => call("GET", "/health"),
    registry: () => call("GET", "/registry"),
    firms: () => call("GET", "/firms"),
    template: () => call("GET", "/template"),
    saveStrategy: (text) => call("POST", "/strategies", { text }),
    check: (sha256) => call("POST", "/check", { sha256 }),
    windows: (root) => call("GET", "/windows", undefined, { root }),
    preview: (req) => call("POST", "/runs/preview", req),
    commit: (previewId) => call("POST", "/runs/commit", { preview_id: previewId, confirm: true }),
    confirm: (req) => call("POST", "/runs/confirm", req),
    job: (jobId) => call("GET", `/jobs/${id(jobId)}`),
    currentJob: () => call("GET", "/jobs/current"),
    cancelJob: (jobId) => call("POST", `/jobs/${id(jobId)}/cancel`, {}),
    runs: () => call("GET", "/runs"),
    run: (runId) => call("GET", `/runs/${id(runId)}`),
    equity: (runId) => call("GET", `/runs/${id(runId)}/equity`),
    suite: (runId) => call("GET", `/runs/${id(runId)}/suite`),
    trades: (runId, offset, limit) => call("GET", `/runs/${id(runId)}/trades`, undefined, { offset, limit }),
    prop: (runId) => call("GET", `/runs/${id(runId)}/prop`),
    analysis: (runId) => call("GET", `/runs/${id(runId)}/analysis`),
    bars: (runId, q) => call("GET", `/runs/${id(runId)}/bars`, undefined, { start: q.start, end: q.end, max_bars: q.max_bars }),
    exportRun: async (runId) => {
      const doc = await call<unknown>("GET", `/runs/${id(runId)}/export`);
      return { saved: true, text: JSON.stringify(doc, null, 2) };
    },
    shutdown: () => call("POST", "/shutdown", {}),
  };
}
