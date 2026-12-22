"""The AST inventory of dated readers in src/pfb and scripts.

Every call that constructs a DataGateway or reads a tabular file (polars / pandas read_parquet, scan_parquet,
read_parquet_schema, read_csv, scan_csv; pyarrow pq.read_*, pq.ParquetFile) must appear in ALLOWED with its
exact count and the reason it is not a bypass of the gateway's closed and designated windows. A new reader, or
one more call in a listed file, fails the suite: it must either go through the DataGateway (bars) or the
day-input loader (pfb.engine.dayinputs), or be added here with its reason after review. An entry whose call is
gone fails too (the list stays exact).
"""

from __future__ import annotations

import ast
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SCANNED = ("src/pfb", "scripts")
GATEWAY = "DataGateway"
NAME_PREFIXES = ("read_parquet", "scan_parquet", "read_csv", "scan_csv")
PYARROW_OWNERS = frozenset({"pq", "pyarrow.parquet"})

BARS = "bars: the DataGateway itself (closed windows, then the designated window and grant)"
GATEWAY_SITE = "constructs the public DataGateway (pinned closed and designated tables)"
RUN_ARTIFACT = "a run's own artifacts (trades / daily / equity_minute of runs/<id>), written by the engine"
DAY_TABLE = "a day-input table, pinned by sha256 (engine path: pfb.engine.dayinputs)"
FOOTER = "catalog building: footer facts and the trade_date label column of a store file, no price row"

ALLOWED: dict[tuple[str, str], tuple[int, str]] = {
    ("src/pfb/data/gateway.py", "pl.scan_parquet"): (1, BARS),
    ("src/pfb/data/gateway.py", "pq.read_schema"): (1, BARS),
    ("src/pfb/engine/run.py", GATEWAY): (1, GATEWAY_SITE),
    ("src/pfb/runner/deps.py", GATEWAY): (1, GATEWAY_SITE),
    ("src/pfb/demo.py", GATEWAY): (1, GATEWAY_SITE),  # the demo on the synthetic demo store
    ("src/pfb/api/bars.py", GATEWAY): (1, GATEWAY_SITE),
    ("src/pfb/data/catalog.py", "pq.read_table"): (1, FOOTER),
    ("src/pfb/data/catalog.py", "pq.ParquetFile"): (1, FOOTER),
    ("src/pfb/engine/dayinputs.py", "pl.read_parquet"): (1, DAY_TABLE),
    ("src/pfb/analysis/pbo.py", "pl.read_parquet"): (1, RUN_ARTIFACT),
    ("src/pfb/dash/data.py", "pl.read_parquet"): (2, RUN_ARTIFACT),
    ("src/pfb/dash/data.py", "pl.scan_parquet"): (1, RUN_ARTIFACT),
    ("src/pfb/prop/days.py", "pl.read_parquet_schema"): (2, RUN_ARTIFACT),  # + trades exit_reason
    ("src/pfb/prop/days.py", "pl.read_parquet"): (2, RUN_ARTIFACT),
    ("src/pfb/confirm/verdict_io.py", "pl.read_parquet"): (1, RUN_ARTIFACT),
    ("src/pfb/book/inputs.py", "pl.read_parquet"): (1, RUN_ARTIFACT),  # member runs, folders hash-checked
}


def _callee(node: ast.Call) -> str | None:
    """The dotted callee of a reader call, or None for any other call."""
    func = node.func
    if isinstance(func, ast.Name):
        name, owner = func.id, ""
    elif isinstance(func, ast.Attribute):
        name, owner = func.attr, ast.unparse(func.value)
    else:
        return None
    dotted = f"{owner}.{name}" if owner else name
    if name == GATEWAY or (name == "for_synthetic_stores" and owner.endswith(GATEWAY)):
        return GATEWAY
    if name.startswith(NAME_PREFIXES) or name == "ParquetFile":
        return dotted
    if owner in PYARROW_OWNERS and name.startswith("read"):
        return dotted
    return None


def inventory(repo: Path = REPO) -> Counter[tuple[str, str]]:
    found: Counter[tuple[str, str]] = Counter()
    for base in SCANNED:
        for path in sorted((repo / base).rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            rel = path.relative_to(repo).as_posix()
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and (callee := _callee(node)) is not None:
                    found[(rel, callee)] += 1
    return found


def test_every_dated_reader_is_on_the_allowlist_with_its_exact_count() -> None:
    # Arrange
    found = inventory()
    # Act
    unexpected = {key: n for key, n in found.items() if key not in ALLOWED or ALLOWED[key][0] != n}
    gone = sorted(key for key in ALLOWED if key not in found)
    # Assert
    assert unexpected == {}, f"a dated reader is not on the allowlist (or its count changed): {unexpected}"
    assert gone == [], f"allowlisted readers no longer present: {gone}"


def test_the_scan_sees_each_reader_form(tmp_path: Path) -> None:
    # Arrange: a fake repository with one call of each form and one unrelated call
    (tmp_path / "src" / "pfb").mkdir(parents=True)
    (tmp_path / "scripts").mkdir()
    (tmp_path / "src" / "pfb" / "m.py").write_text(
        "pl.read_parquet(p)\npl.scan_parquet(p)\npl.read_csv(p)\npq.read_table(p)\npq.ParquetFile(p)\n"
        "DataGateway(a, b, c, d, e)\nDataGateway.for_synthetic_stores(a)\npd.read_parquet(p)\nlen(p)\n",
        encoding="utf-8",
    )
    # Act
    found = inventory(tmp_path)
    # Assert
    assert found == Counter({
        ("src/pfb/m.py", "pl.read_parquet"): 1, ("src/pfb/m.py", "pl.scan_parquet"): 1,
        ("src/pfb/m.py", "pl.read_csv"): 1, ("src/pfb/m.py", "pq.read_table"): 1,
        ("src/pfb/m.py", "pq.ParquetFile"): 1, ("src/pfb/m.py", GATEWAY): 2,
        ("src/pfb/m.py", "pd.read_parquet"): 1,
    })  # fmt: skip


def test_no_pfb_code_reads_order_book_snapshots() -> None:
    """No reader of book snapshots exists (cost calibration reads upstream's pinned aggregate)."""
    hits = [
        path.relative_to(REPO).as_posix()
        for base in SCANNED
        for path in (REPO / base).rglob("*.py")
        if any(word in path.read_text(encoding="utf-8") for word in ("mbp-10", "mbp10", "mbo-", "tbbo"))
    ]
    assert hits == []
