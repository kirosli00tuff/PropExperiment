import sys, json, struct, csv
from pathlib import Path
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
import numpy as np, zstandard
sys.path.insert(0, "reports/stage_e33_briefs/work/pipeline")
import guard33
D = Path("data/vendor/databento/GLBX.MDP3/mbp-1/Z3_ZL_v_0")
S = Path("/mnt/large-storage/market_data/PropExperiment/derived/e33/split/ZL")
CT = ZoneInfo("America/Chicago"); UTC = ZoneInfo("UTC")
def bounds(d):
    day = date.fromisoformat(d)
    a = datetime.combine(day - timedelta(days=1), datetime.min.time(), CT).replace(hour=16)
    b = datetime.combine(day, datetime.min.time(), CT).replace(hour=16)
    return int(a.timestamp()) * 10**9, int(b.timestamp()) * 10**9
dates = ["2020-12-01", "2021-01-04", "2024-02-29"]
bnd = {d: bounds(d) for d in dates}
for d in dates: print(d, "bounds ns", bnd[d])
man = json.load(open(guard33.check_path(D / "manifest.json")))
tsv = {r["file"]: int(r["records"]) for r in csv.DictReader(open("reports/stage_e34_briefs/work/DataFacts-SonnetHigh/file_table_zl_mbp1.tsv"), delimiter="\t")}
files = sorted(D.glob("range=*.dbn.zst"))
print("files", len(files), "manifest n_verified", man["n_verified"], "tsv rows", len(tsv))
nraw = {d: 0 for d in dates}; allok = True
REC = 80; CH = 2_000_000
for f in files:
    p = guard33.check_path(f)
    lo = [d for d in dates if True]
    total = 0; hits = {d: 0 for d in dates}
    with open(p, "rb") as fh:
        r = zstandard.ZstdDecompressor().stream_reader(fh)
        hdr = r.read(8)
        assert hdr[:3] == b"DBN", "bad magic"
        ver = hdr[3]; mlen = struct.unpack("<I", hdr[4:8])[0]
        r.read(mlen)
        first = True; buf = b""
        while True:
            chunk = r.read(REC * CH)
            if not chunk: break
            buf += chunk
            n = len(buf) // REC
            if n == 0: continue
            a = np.frombuffer(buf, dtype=np.uint8, count=n * REC).reshape(n, REC)
            if first:
                assert a[0, 0] * 4 == REC, f"record length {a[0,0]*4}"
                first = False
            ts = np.ascontiguousarray(a[:, 32:40]).view("<u8").ravel()
            total += n
            for d in dates:
                hits[d] += int(((ts >= bnd[d][0]) & (ts < bnd[d][1])).sum())
            buf = buf[n * REC:]
        assert len(buf) == 0, f"trailing {len(buf)} bytes"
    month = None
    for k in tsv:
        if k in p.name or False: pass
    # month key from filename start date + 1 day (file starts 22Z on last day of previous month)
    st = datetime.strptime(p.name[6:21], "%Y-%m-%dT%H%M").replace(tzinfo=UTC) + timedelta(hours=2)
    month = p.name
    ok = tsv.get(month) == total
    allok &= ok
    for d in dates: nraw[d] += hits[d]
    print(p.name, "ver", ver, "records", total, "tsv", tsv.get(month), "match", ok, {d: hits[d] for d in dates if hits[d]})
print("per-file counts all match tsv:", allok)
res = True
for d in dates:
    arr = np.load(guard33.check_path(S / f"{d}.npy"), mmap_mode="r")
    ns = arr.shape[0]
    mp = json.load(open(S / "split_manifest.json"))["per_date_records"].get(d)
    ok = ns == nraw[d]; res &= ok
    print(d, "N_split", ns, "N_raw", nraw[d], "manifest_per_date", mp, "EQUAL" if ok else "MISMATCH")
print("STEP4", "PASS" if (res and allok) else "FAIL")
