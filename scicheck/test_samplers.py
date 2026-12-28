"""Feed known results into the standalone samplers without installing the libraries."""
import collections
import contextlib
import io
import math
from pathlib import Path
import sys
import unittest


class Samplers(unittest.TestCase):
    def test_comparison_and_status(self):
        # The programs can each be copied alone. Run their actual counting
        # loops with a one-pair target and a nonzero relative allowance.
        loops = {}
        for path in (Path(__file__).resolve().parents[1] / "random").glob("*.py"):
            text = path.read_text(encoding="utf-8")
            if "undefined pairs" in text:
                start = text.index("drawn, failed, undefined, worst, failures =")
                loops[path.name] = compile(text[start:], str(path), "exec")
        self.assertIn("pandas-rolling-sem.py", loops)
        for name, loop in loops.items():
            for a, b, status, counts in [
                (1, 1, 0, "1 pairs, 0 failures"),
                (2, 1, 1, "1 pairs, 1 failures"),
                (1, math.inf, 1, "1 pairs, 1 failures"),
                (1, -math.inf, 1, "1 pairs, 1 failures"),
                (math.inf, 1, 1, "1 pairs, 1 failures"),
                (math.inf, math.inf, 2, "0 pairs, 0 failures"),
            ]:
                with self.subTest(script=name, actual=a, reference=b):
                    output = io.StringIO()
                    with contextlib.redirect_stdout(output), self.assertRaises(SystemExit) as result:
                        exec(loop, dict(collections=collections, math=math, sys=sys, seed=1,
                                        COUNT=1, RTOL=1e-9, ATOL=0, draw=lambda: ("probe", (a, b)),
                                        pair=lambda x, y: (x, y)))
                    self.assertIn(counts, output.getvalue())
                    self.assertEqual(result.exception.code, status)
