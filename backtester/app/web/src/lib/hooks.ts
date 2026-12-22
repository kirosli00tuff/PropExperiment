import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError } from "../api/client";
import type { Job } from "../api/types";
import { useConfig } from "./context";

export interface Loaded<T> {
  data: T | null;
  error: ApiError | null;
  loading: boolean;
  reload: () => void;
}

/** One read: runs again when `deps` change; a stale answer never overwrites a newer one. */
export function useLoad<T>(fn: () => Promise<T>, deps: readonly unknown[]): Loaded<T> {
  const [state, setState] = useState<{ data: T | null; error: ApiError | null; loading: boolean }>({ data: null, error: null, loading: true });
  const [tick, setTick] = useState(0);
  const latest = useRef(0);
  useEffect(() => {
    const mine = ++latest.current;
    setState((s) => ({ ...s, loading: true, error: null }));
    fn().then(
      (data) => {
        if (latest.current === mine) setState({ data, error: null, loading: false });
      },
      (e: unknown) => {
        if (latest.current !== mine) return;
        const error = e instanceof ApiError ? e : new ApiError("Error", e instanceof Error ? e.message : String(e), 0);
        setState({ data: null, error, loading: false });
      },
    );
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, tick]);
  const reload = useCallback(() => setTick((t) => t + 1), []);
  return { ...state, reload };
}

/** Polls a job every pollMs until it leaves "running" (one job at a time; a poll survives a page reload). */
export function useJob(jobId: string | null): { job: Job | null; error: ApiError | null } {
  const { api, pollMs } = useConfig();
  const [job, setJob] = useState<Job | null>(null);
  const [error, setError] = useState<ApiError | null>(null);
  useEffect(() => {
    if (!jobId) {
      setJob(null);
      return;
    }
    let stopped = false;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const tick = async () => {
      try {
        const next = await api.job(jobId);
        if (stopped) return;
        setJob(next);
        setError(null);
        if (next.state === "running") timer = setTimeout(tick, pollMs);
      } catch (e) {
        if (stopped) return;
        setError(e instanceof ApiError ? e : new ApiError("Error", String(e), 0));
        timer = setTimeout(tick, pollMs * 3);
      }
    };
    void tick();
    return () => {
      stopped = true;
      if (timer) clearTimeout(timer);
    };
  }, [api, jobId, pollMs]);
  return { job, error };
}
