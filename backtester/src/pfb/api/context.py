"""What one API process knows: where it reads and writes (DashConfig), its token and port, the window sources,
the job slot and the previews. `service(state)` points pfb.app at the config's ledger,
runs and repository exactly as the dashboard's child bootstrap does (pfb.dash.actions.CHILD_BOOTSTRAP)."""

from __future__ import annotations

import contextlib
import threading
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field, replace
from datetime import date
from pathlib import Path
from typing import Any

from pfb.dash.data import DashConfig
from pfb.dash.windows import Sources

RunNFn = Callable[[], int]
KEPT_PREVIEWS = 20


@dataclass(frozen=True)
class Preview:
    """A built, saved and dry-run hypothesis waiting for its commit and confirm (nothing counted yet)."""

    preview_id: str
    sha256: str
    upload_rel: str
    hypothesis_id: str
    hyp_rel: str
    root: str
    windows: tuple[tuple[date, date], ...]
    n: int
    confirm_text: str
    code_change: str | None
    # sha256 of the hypothesis bytes the preview showed; "" (unknown) fails every later pin check
    hyp_sha256: str = ""


@dataclass
class ApiState:
    config: DashConfig
    token: str
    port: int
    is_default_config: bool
    sources: Sources = field(default_factory=Sources)
    lock_path: Path | None = None
    dist_dir: Path | None = None
    allowed_origins: frozenset[str] = frozenset()
    on_shutdown: Callable[[], None] | None = None
    # N of the ledger registration and trials append to; None: this repository's default ledger
    run_n_fn: RunNFn | None = None
    previews: dict[str, Preview] = field(default_factory=dict)
    previews_lock: threading.Lock = field(default_factory=threading.Lock)
    slot: Any = None  # pfb.api.jobs.JobSlot, set by create_app

    def add_preview(self, preview: Preview) -> list[Preview]:
        """Keep preview; drop (and return) every earlier preview of the same upload (a new preview
        replaces the old one) and the oldest beyond KEPT_PREVIEWS."""
        with self.previews_lock:
            dropped = [p for p in self.previews.values() if p.sha256 == preview.sha256]
            for old in dropped:
                del self.previews[old.preview_id]
            self.previews[preview.preview_id] = preview
            while len(self.previews) > KEPT_PREVIEWS:
                oldest = next(iter(self.previews))
                dropped.append(self.previews.pop(oldest))
            return dropped

    def preview(self, preview_id: str) -> Preview | None:
        with self.previews_lock:
            return self.previews.get(preview_id)


def registry_overrides(config: DashConfig) -> Mapping[str, Any]:
    """pfb.app.using(...) arguments that point the app at config (the child bootstrap's branch)."""
    from pfb.registry.api import RegistryConfig
    from pfb.runner.deps import default_deps

    pe = config.pe_root or config.repo_root
    registry = replace(RegistryConfig.for_repo(pe, config.repo_root), registry_path=config.ledger_path)
    deps = replace(default_deps(), registry_config=lambda: registry)
    return {"deps": deps, "runs_dir": config.runs_dir, "ledger": config.ledger_path}


@contextlib.contextmanager
def service(state: ApiState) -> Iterator[None]:
    """pfb.app as is with this repository's defaults, else pointed at the config (per call, per thread)."""
    if state.is_default_config:
        yield
        return
    from pfb import app as pfb_app

    with pfb_app.using(**registry_overrides(state.config)):
        yield
