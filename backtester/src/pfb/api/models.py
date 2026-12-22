"""Request bodies (pydantic; unknown fields refused). Only a sha256, a preview id, a job id, a check id, a
root
and dates ever arrive: no endpoint takes a file path."""

from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict, Field

SHA256_PATTERN = r"^[0-9a-f]{64}$"
TOKEN_PATTERN = r"^[0-9a-f]{8,64}$"
ID_PATTERN = r"^[A-Za-z0-9_.-]{1,64}$"
MAX_TEXT = 1024 * 1024
MAX_WINDOWS = 64
MAX_PLANS = 64
MAX_FIELD = 4000


class Body(BaseModel):
    model_config = ConfigDict(extra="forbid")


class StrategyIn(Body):
    text: str = Field(max_length=MAX_TEXT)


class CheckIn(Body):
    sha256: str = Field(pattern=SHA256_PATTERN)


class WindowIn(Body):
    first: date
    last: date


class PreviewIn(Body):
    sha256: str = Field(pattern=SHA256_PATTERN)
    windows: list[WindowIn] = Field(min_length=1, max_length=MAX_WINDOWS)
    plans: list[str] = Field(default_factory=list, max_length=MAX_PLANS)
    full_grid: bool = False
    statement: str = Field(default="", max_length=MAX_FIELD)
    target_edge_cents: int = 0
    event_costs: str = "off"
    event_stance: str = Field(default="", max_length=MAX_FIELD)


class CommitIn(Body):
    preview_id: str = Field(pattern=TOKEN_PATTERN)
    confirm: bool = False


class ConfirmIn(Body):
    preview_id: str = Field(pattern=TOKEN_PATTERN)
    n_expected: int
    confirm_text: str = Field(max_length=MAX_FIELD)
    allow_code_change: bool = False


class EngineCheckIn(Body):
    check_id: str = Field(pattern=ID_PATTERN)
