"""Latent-difference probe (synthetic): FeatureCoder's one-sided-pair stream for F10.9 (test_feat36.py lines 697-705)
through both implementations (lt12_adapters36). A: window invalid (FeatureCoder-2 (b)); B: the pair adds 0 and the
window stays valid (FeatureCoder2-16). Not exercised by the 20 B3 dates (F10_1..F10_3 and F10_9 agree there)."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tests_b4"))
import lt12_adapters36 as la  # noqa: E402

tf = la._load(HERE.parent / "tests" / "test_feat36.py", "lt12_fc_test_feat36")
W, R, P, T, U = tf.W, tf.R, tf.P, tf.T, tf.UNDEF
rows = [R(W(9, 0, 10), P, 10, P + T, 6), R(W(9, 1), P, 10, U, 0, act=tf.ACT_C),
        R(W(9, 1, 30), P, 10, P + T, 6, act=tf.ACT_A), R(W(9, 3), P, 7, P + T, 6, act=tf.ACT_C)]
rec = tf.recs(rows)
for t, lab in ((W(9, 5), "i=30 (window holds the one-sided pairs)"), (W(9, 7), "i=32 (window clear of them)")):
    a = la.adapter_a(rec, t, tf.DAY, tf.FRONT)["F10_9"]
    b = la.adapter_b(rec, t, tf.DAY, tf.FRONT)["F10_9"]
    print(f"F10_9 at {lab}: A {a} B {b}")
