"""A ledger append is ONE write() call of the whole line, so a SIGKILL lands before or after
it, never between two partial writes; a short write (disk full) is rolled back to the old size and refused.
Temporary ledgers only."""

from __future__ import annotations

import os

import pytest
from registry_env import Env  # pyright: ignore[reportMissingImports]

from pfb.registry import chain
from pfb.registry.api import begin, read_state
from pfb.registry.errors import AppendFailed


def test_an_append_is_one_write_of_the_whole_line(genesis_env: Env, monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange
    calls: list[bytes] = []
    real_write = os.write

    def recording(fd: int, data: bytes) -> int:
        calls.append(bytes(data))
        return real_write(fd, data)

    monkeypatch.setattr(chain.os, "write", recording)
    # Act
    begin(genesis_env.request("synthetic"), config=genesis_env.config)
    # Assert: one call, holding the full line and its newline
    path = genesis_env.config.registry_path
    assert len(calls) == 1 and calls[0].endswith(b"\n")
    assert path.read_bytes().endswith(calls[0])


def test_a_short_write_is_rolled_back_and_refused(genesis_env: Env, monkeypatch: pytest.MonkeyPatch) -> None:
    # Arrange: the kernel writes only part of the line (as on a full disk)
    path = genesis_env.config.registry_path
    before = path.read_bytes()
    real_write = os.write

    def short(fd: int, data: bytes) -> int:
        return real_write(fd, bytes(data)[: len(data) // 2])

    monkeypatch.setattr(chain.os, "write", short)
    # Act
    with pytest.raises(AppendFailed):
        begin(genesis_env.request("synthetic"), config=genesis_env.config)
    # Assert: the file is byte-for-byte what it was, and the chain still reads
    assert path.read_bytes() == before
    monkeypatch.undo()
    assert read_state(genesis_env.config).records == 1
