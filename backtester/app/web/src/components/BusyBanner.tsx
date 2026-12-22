import { useEffect, useState } from "react";
import { useConfig } from "../lib/context";

/** Polls GET /health and shows a banner while another action holds the machine's one lock. */
export function BusyBanner() {
  const { api, pollMs } = useConfig();
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    let stopped = false;
    let timer: ReturnType<typeof setTimeout> | undefined;
    const tick = async () => {
      try {
        const h = await api.health();
        if (!stopped) setBusy(h.busy === true);
      } catch {
        if (!stopped) setBusy(false);
      }
      if (!stopped) timer = setTimeout(tick, pollMs * 2);
    };
    void tick();
    return () => {
      stopped = true;
      if (timer) clearTimeout(timer);
    };
  }, [api, pollMs]);
  if (!busy) return null;
  return (
    <div className="busy-banner" role="status" data-testid="busy-banner">
      Another action is running: one at a time on this machine. Anything that needs the lock is refused until it finishes.
    </div>
  );
}
