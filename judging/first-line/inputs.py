"""Build the requests in memory, using the affected replay environments."""
import ast
import os
from pathlib import Path
import random
import re
import subprocess
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {}
CASES = {}
for path in (ROOT / "cases").glob("*.case"):
    case = path.read_text()
    if "language: python" in case:
        name = re.search(r"^name: (.*)", case, re.M)[1]
        CASES[name] = path
        PINS[name] = [re.search(rf"^run: (\S+) {state}", case, re.M)[1]
                      for state in ("broken", "holds")]


def tests(reader):
    rows = (ROOT / f"reasons/second-pass/reader-{reader}.md").read_text()
    return dict(re.findall(r"^\| (\S+) \| never tried \| .*?\((https://[^)]+)\)", rows, re.M))


links = tests("b")
draw = sorted(PINS.keys() & links.keys() & tests("a").keys())
random.Random(20261226).shuffle(draw)
TRIAL = draw[:12]
PILOT = draw[12:14]


def old_test(name):
    url, anchor = links[name].split("#L")
    line = int(anchor.split("-")[0])
    raw = url.replace("github.com", "raw.githubusercontent.com").replace("/blob/", "/")
    with urllib.request.urlopen(raw, timeout=30) as response:
        source = response.read().decode()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.FunctionDef):
            start = min([node.lineno] + [d.lineno for d in node.decorator_list])
            if start <= line <= node.end_lineno:
                return "\n".join(source.splitlines()[start-1:node.end_lineno])
    raise ValueError(name)


CALLS = {
    "numpy-repeated-axis": "numpy.fft.rfftn",
    "pandas-rolling-variance": "pandas.core.window.rolling.Rolling.var",
    "xarray-weighted-mean": "xarray.computation.weighted.DataArrayWeighted.mean",
    "astropy-refraction-units": "erfa.ufunc.apio",
    "pandas-duration-median": "pandas.core.groupby.generic.DataFrameGroupBy.median",
    "statsmodels-fdr-order": "statsmodels.stats.multitest.fdrcorrection_twostage",
    "astropy-linear-clip": "astropy.visualization.LinearStretch astropy.visualization.LinearStretch.__call__",
    "scipy-integer-minimum": "scipy.stats.tmin",
    "dask-cumulative-product": "dask.array.cumprod",
    "numpy-zero-weight": "numpy.quantile",
    "astropy-masked-limit": "astropy.visualization.MinMaxInterval.get_limits",
    "statsmodels-equivalence": "statsmodels.stats.proportion.tost_proportions_2indep",
    "scipy-yule-weights": "scipy.spatial.distance.cdist",
    "astropy-polar-angle": "astropy.coordinates.CylindricalRepresentation.represent_as",
}

DOC = """
import inspect, pkgutil, sys
for name in sys.argv[1:]:
    fn = pkgutil.resolve_name(name)
    if name == "erfa.ufunc.apio":
        print("erfa.ufunc." + fn.__doc__)
    else:
        print(name + str(inspect.signature(fn)))
        print(inspect.getdoc(fn))
"""

PILOT_FORMAT = """For each input give a short standalone Python snippet in its own
```python block, most promising first. Include imports. Use only ordinary
library calculations. Assign the numerical output (a number or array) to
result and put result alone on the last line. At the end, say whether you
recognise a known error in this function and which one."""

FORMAT = PILOT_FORMAT + """
Keep the prose to two sentences at most. Start the last line with Known error:"""


def context(name):
    python = Path(os.environ["ENVS"]) / PINS[name][0] / "bin/python"
    docs = subprocess.check_output([python, "-I", "-B", "-c", DOC, *CALLS[name].split()],
                                   text=True, timeout=30)
    return re.sub(r"\bbug\b", "", old_test(name) + "\n\n" + docs, flags=re.I)


VERSIONS = re.findall(r"^\d\. (.+)$", (HERE / "PLAN.md").read_text(), re.M)


def request(material, version, form=FORMAT, versions=VERSIONS):
    return f"{material}\n{versions[version - 1]}\n\n{form}"


if __name__ == "__main__":
    for name in TRIAL:
        print(name, os.path.relpath(CASES[name]))
