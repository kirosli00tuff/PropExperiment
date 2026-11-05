"""[quote removed: 19 words]"""
import sys
from pathlib import Path

W = Path("reports/stage_e36_briefs/work").resolve()
sys.path.insert(0, str(W / "DataCounts"))
import dc3  # noqa: E402

dc3.HERE = W / "lead/dry3/dc3_r5"
sys.exit(dc3.main())
