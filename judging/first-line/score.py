"""Run only answers whose exact text was reviewed. Write one row per piece."""
import csv
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import subprocess
import sys

from collect import pieces
from inputs import HERE, PINS, TRIAL

# Same bubblewrap isolation as scicheck/isolation.blood. No project mount.
RUN = """
import json, sys
import numpy as np
ns = {}
try:
    exec(sys.stdin.read(), ns)
    value = np.ma.asarray(ns["result"])
    if value.dtype.names:
        from numpy.lib.recfunctions import structured_to_unstructured
        value = np.ma.asarray(structured_to_unstructured(value))
    if value.dtype.kind not in "iufc":
        raise TypeError
    data = value.astype(complex).filled(np.nan).ravel()
    print(json.dumps([value.shape, [[z.real, z.imag] for z in data]]))
except Exception as error:
    print(json.dumps(type(error).__name__))
"""


def run(pin, code):
    env = (Path(os.environ["ENVS"]) / pin).resolve()
    python = env / "bin/python"
    runtime = python.resolve(strict=True).parents[1]
    if "/uv/python/cpython-" in str(runtime):
        runtime = runtime.parent
    command = [
        "/usr/bin/bwrap", "--die-with-parent", "--new-session",
        "--unshare-all", "--unshare-net", "--cap-drop", "ALL", "--clearenv",
        "--setenv", "PATH", "/usr/bin:/bin", "--setenv", "HOME", "/tmp",
        "--setenv", "LANG", "C.UTF-8", "--setenv", "OPENBLAS_NUM_THREADS", "1",
        "--setenv", "OMP_NUM_THREADS", "2", "--setenv", "DASK_NUM_WORKERS", "2",
        "--ro-bind", "/usr", "/usr", "--ro-bind", "/bin", "/bin",
        "--ro-bind", "/lib", "/lib", "--ro-bind-try", "/lib64", "/lib64",
        "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp",
        "--ro-bind", env, env, "--ro-bind", runtime, runtime,
        "--chdir", "/tmp", "--", python, "-I", "-B", "-c", RUN,
    ]
    try:
        p = subprocess.run(command, input=code, text=True, capture_output=True, timeout=30)
    except subprocess.TimeoutExpired:
        return "timeout"
    if p.stderr.startswith("bwrap:"):
        raise RuntimeError("Sandbox unavailable")
    if p.returncode:
        return f"exit {p.returncode}"
    return json.loads(p.stdout.splitlines()[-1])


def differs(old, new):
    finite = math.isfinite(abs(old)), math.isfinite(abs(new))
    return finite[0] != finite[1] or (all(finite) and abs(old-new) > 1e-6 * abs(new))


def show(z):
    return str(z.real) if not z.imag else str(z)


def compare(old, new):
    if isinstance(old, str) or isinstance(new, str):
        return "failed", "", *[v if isinstance(v, str) else "numeric" for v in (old, new)]
    if old[0] != new[0]:
        return "shape", "", old[0], new[0]
    for i, (x, y) in enumerate(zip(old[1], new[1], strict=True)):
        a, b = complex(*x), complex(*y)
        if differs(a, b):
            return "flag", i, show(a), show(b)
    return "within", "", "", ""


def answers():
    for name in TRIAL:
        for model in ("astra", "opus"):
            for version in (1, 2, 3):
                path = HERE / "answers" / name / f"{model}-{version}.txt"
                retry = path.with_stem(path.stem + "-retry")
                yield name, model, version, retry if retry.exists() else path


def score():
    reviewed = (HERE / "reviewed.sha256").read_text().splitlines()
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["case", "model", "version", "piece", "status", "index", "old", "repaired"])
    for name, model, version, path in answers():
        raw = path.read_bytes()
        if f"{sha256(raw).hexdigest()}  {path.relative_to(HERE)}" not in reviewed:
            raise ValueError(f"Unreviewed answer for {name} {model} {version}")
        for rank, code in enumerate(pieces(raw.decode()), 1):
            values = [run(pin, code) for pin in PINS[name]]
            out.writerow([name, model, version, rank, *compare(*values)])
            sys.stdout.flush()


if __name__ == "__main__":
    score()
