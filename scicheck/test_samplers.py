"""Feed known results into the standalone samplers without installing the libraries."""
import collections
import contextlib
import io
import math
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch, Mock


ROOT = Path(__file__).resolve().parents[1]


class Samplers(unittest.TestCase):
    def test_comparison_and_status(self):
        # The programs can each be copied alone. Run their actual counting
        # loops with a one-pair target and a nonzero relative allowance.
        loops = {}
        for path in (ROOT / "random").glob("*.py"):
            text = path.read_text(encoding="utf-8")
            if "undefined pairs" in text:
                start = text.index("drawn, failed, undefined, worst, failures =")
                loops[path.name] = compile(text[start:], str(path), "exec")
        self.assertIn("pandas-rolling-sem.py", loops)
        for name, loop in loops.items():
            # Dask checks exact integer products, even with a nonzero RTOL.
            exact = name == "dask-cumulative-product.py"
            for a, b, status, counts in [
                (1, 1, 0, "1 pairs, 0 failures"),
                (999999999, 1000000000, int(exact), f"1 pairs, {int(exact)} failures"),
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

    def test_second_sampler_includes_the_boundary(self):
        path = ROOT / "random/second/draw.py"
        text = path.read_text()
        loop = compile(text[text.index("count = bad = errors ="):], str(path), "exec")
        for observed, status in [(6, 0), (7, 1)]:  # half of four allows two
            with patch.object(sys, "argv", ["draw.py", "sample", "0", "1"]), \
                    contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as result:
                exec(loop, dict(name="test", time=time, end=0, sys=sys, math=math, tol=.5,
                                draw=lambda: (observed, 4)))
            self.assertEqual(result.exception.code, status)

    def test_benchmark_reference_and_allowances(self):
        folder = ROOT / "bench"
        # Capture the predicate sent to GeMTest. No search or library install.
        gmt = Mock()
        with patch.object(sys, "path", [str(folder), *sys.path]), patch.dict(sys.modules, gemtest=gmt):
            relation = runpy.run_path(str(folder / "grid.py"))["relation"]
            relation("example", [1], .5)
            check = gmt.create_metamorphic_relation.call_args.kwargs["relation"]
            self.assertTrue(check(2, 4))
            self.assertFalse(check(7, 4))
            agrees = runpy.run_path(str(folder / "bounds.py"))["agrees"]
            # This historical experiment used 0.1%, even though the rule later changed.
            self.assertTrue(agrees(1001, 1000))
            self.assertFalse(agrees(1002, 1000))

    def test_benchmark_needs_a_failing_exit(self):
        with tempfile.TemporaryDirectory() as work, patch.dict(os.environ, W=work):
            run = runpy.run_path(str(ROOT / "bench/run.py"))["run"]
            pair = b'PAIR ["input", 1, 3, 4]\n'
            for code, verdict in [(1, "violation"), (0, "pass")]:
                result = subprocess.CompletedProcess([], code, pair * 2, b"")
                with patch.object(subprocess, "run", return_value=result):
                    self.assertEqual(run("same100", Path("sample"), "version", 0)[0], verdict)
