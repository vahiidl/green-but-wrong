"""Run the standalone checks in this interpreter, without installing packages."""
import csv
import os
import runpy
import subprocess
import sys
import traceback
from collections import defaultdict
from importlib.util import find_spec
from pathlib import Path


def check(row):
    project = row["project"]
    module = {"scikit-learn": "sklearn", "geocat-comp": "geocat.comp",
              "RDKit": "rdkit"}.get(project, project)
    path = Path(row["test"])
    try:
        if find_spec(module.split(".")[0]) is None or find_spec(module) is None:
            return "not installed", ""
        names = runpy.run_path(str(path))
        test, = [value for name, value in names.items() if name.startswith("test_")]
        test()
    except Exception as error:
        last = traceback.extract_tb(error.__traceback__)[-1]
        if (isinstance(error, AssertionError) and last.name.startswith("test_")
                and Path(last.filename).resolve() == path.resolve()):
            version = getattr(sys.modules.get(module), "__version__", "unknown")
            return "failed", (f" on {version} at {path}:{last.lineno}\n"
                              f"  Published example: {row['wrong']} instead of {row['right']}. "
                              f"Passed on {row['repaired']}. See cases/versions.md#{project.lower()}")
        return "could not check", f" ({type(error).__name__}: {error})"
    return "passed", ""


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Assertions are disabled. Run without -O or PYTHONOPTIMIZE.")
    with open("cases.csv", encoding="utf-8", newline="") as source:
        cases = [row for row in csv.DictReader(source) if row["language"] == "Python"]
    if not cases or sorted(Path(r["test"]) for r in cases) != sorted(Path("cases").glob("*.py")):
        raise SystemExit("Python cases and cases.csv disagree. Check your copy.")
    results, lines = defaultdict(list), []
    for row in cases:
        status, detail = check(row)
        results[status].append(row["test"])
        lines.append(f"{row['project']} {row['function_name']}: {status}{detail}")
    failed = results["failed"]
    if failed and find_spec("pytest"):
        print("Repeating failures for local values where pytest can show them.", flush=True)
        subprocess.run([sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider",
                        "-q", "--tb=short", "-rN", *failed],
                       env=dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", PYTEST_ADDOPTS=""))
    print("\n".join(lines))
    print(f"Of {len(cases)} checks, {len(failed)} failed, {len(results['passed'])} passed, "
          f"{len(results['not installed'])} not installed, {len(results['could not check'])} could not check.")
    print("A pass covers only the tested inputs. A failure may differ from the published example.")
    if results["could not check"] or len(results["not installed"]) == len(cases):
        sys.exit(2)
    sys.exit(int(bool(failed)))
