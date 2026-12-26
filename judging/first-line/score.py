"""Run only answers whose exact text was reviewed. Write one row per piece."""
import csv
from concurrent.futures import ThreadPoolExecutor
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
except Exception as error:
    print(json.dumps(type(error).__name__))
    sys.exit()
try:
    value = ns["result"]
    if hasattr(value, "unit"):
        value = np.asarray(value)
    value = np.ma.asarray(value)
    if value.dtype.names:
        from numpy.lib.recfunctions import structured_to_unstructured
        value = np.ma.asarray(structured_to_unstructured(value))
    if value.dtype.kind not in "iufc":
        raise TypeError
    data = value.astype(complex).filled(np.nan).ravel()
    print(json.dumps([value.shape, [[z.real, z.imag] for z in data]]))
except Exception:
    print(json.dumps("unreadable"))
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
    if "unreadable" in (old, new):
        return "flag", "", *[v if isinstance(v, str) else "numeric" for v in (old, new)]
    if old == "AssertionError" and not isinstance(new, str):
        return "flag", "", old, "numeric"
    if isinstance(old, str) or isinstance(new, str):
        return "failed", "", *[v if isinstance(v, str) else "numeric" for v in (old, new)]
    if old[0] != new[0]:
        return "shape", "", old[0], new[0]
    for i, (x, y) in enumerate(zip(old[1], new[1], strict=True)):
        a, b = complex(*x), complex(*y)
        if differs(a, b):
            return "flag", i, show(a), show(b)
    return "within", "", "", ""


def layout():
    if len(sys.argv) == 1:
        return HERE, ("astra", "opus"), (1, 2, 3)
    if len(sys.argv) != 2 or Path(sys.argv[1]).resolve() == HERE:
        sys.exit("Supply a separate run folder or omit it for the published trial")
    folder = Path(sys.argv[1])
    settings = json.loads((folder / "requests.json").read_text())
    return folder, (settings["model"],), (1, 2)


def reviewed_pieces(folder, models, versions):
    reviewed = (folder / "reviewed.sha256").read_text().splitlines()
    for name in TRIAL:
        for model in models:
            for version in versions:
                path = folder / "answers" / name / f"{model}-{version}.txt"
                retry = path.with_stem(path.stem + "-retry")
                if retry.exists():
                    path = retry
                raw = path.read_bytes()
                if f"{sha256(raw).hexdigest()}  {path.relative_to(folder)}" not in reviewed:
                    raise ValueError(f"Unreviewed answer for {name} {model} {version}")
                for rank, code in enumerate(pieces(raw.decode()), 1):
                    yield (name, model, version, rank), code


def score(checked, output, decisions=None):
    out = csv.writer(output, lineterminator="\n")
    out.writerow(["case", "model", "version", "piece", "status", "index", "old", "repaired"])
    if decisions:
        flags = csv.writer(decisions, lineterminator="\n")
        flags.writerow(["case", "model", "version", "piece", "verdict", "reason"])
    with ThreadPoolExecutor(4) as pool:
        results = pool.map(lambda c: compare(*[run(pin, c[1]) for pin in PINS[c[0][0]]]), checked)
        rows = [(key, result) for (key, _), result in zip(checked, results)]
    for key, result in rows:
        out.writerow([*key, *result])
        if decisions and result[0] == "flag":
            flags.writerow([*key, "", ""])
        output.flush()


if __name__ == "__main__":
    folder, models, versions = layout()
    checked = list(reviewed_pieces(folder, models, versions))
    if folder == HERE:
        score(checked, sys.stdout)
    else:
        with (folder / "scores.csv").open("x") as output, \
                (folder / "differences.csv").open("x") as decisions:
            score(checked, output, decisions)
