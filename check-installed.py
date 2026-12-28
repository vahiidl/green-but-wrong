import ast, csv, sys, traceback
from collections import Counter
from importlib.util import find_spec
from pathlib import Path

PLAIN = str.maketrans({"×": "x", "Å": "angstrom", "°": "deg", "−": "-", "∞": "inf"})


def check(row):
    project, path = row["project"], Path(row["test"])
    module = {"scikit-learn": "sklearn", "geocat-comp": "geocat.comp", "RDKit": "rdkit"}.get(project, project)
    name = f"{project} {row['function_name']}"
    try:
        if find_spec(module.split(".")[0]) is None or find_spec(module) is None:
            return "absent", project
        # A plain AssertionError usually omits the value, and a second call may differ.
        # Rewrite in memory to keep the value from the actual call without changing the file.
        # Mark each assertion reached so an early return cannot earn a pass.
        tree = ast.parse(path.read_bytes(), str(path))
        assertions = [n for n in ast.walk(tree) if isinstance(n, ast.Assert)]
        pending = {n.lineno for n in assertions}
        for node in assertions:
            capture = ast.NamedExpr(ast.Name("_got", ast.Store()), node.test)
            if isinstance(node.test, ast.Compare):
                capture.value, node.test.left = node.test.left, capture
            elif isinstance(node.test, ast.Call) and getattr(node.test.func, "id", "") == "isclose":
                capture.value, node.test.args[0] = node.test.args[0], capture
            else:
                node.test = capture
            node.msg = ast.Name("_got", ast.Load())
            # discard returns None, so the assertion still evaluates its original condition.
            mark = ast.parse(f"_pending.discard({node.lineno})", mode="eval").body
            node.test = ast.BoolOp(ast.Or(), [mark, node.test])
        scope = {"__file__": str(path), "__name__": path.stem, "_pending": pending}
        exec(compile(ast.fix_missing_locations(tree), str(path), "exec"), scope)
        test, = [value for key, value in scope.items() if key.startswith("test_")]
        test()
        if not assertions or pending:
            raise RuntimeError("not all assertions ran")
    except Exception as error:
        last = traceback.extract_tb(error.__traceback__)[-1]
        if isinstance(error, AssertionError) and error.args and last.filename == str(path) and last.name != "<module>":
            version = getattr(sys.modules.get(module), "__version__", "unknown")
            example = f"{row['wrong']} instead of {row['right']}".replace("2⁵³", "2**53").translate(PLAIN)
            value = error.args[0]
            if isinstance(value, list) and len(value) > 8:
                value = ", ".join(f"{n} x {v}" for v, n in Counter(map(str, value)).items())
            return "failed", (f"{name}: got {value} on {version} ({path}:{last.lineno}). "
                              f"Published example: {example}. "
                              f"Passed on {row['repaired']}. See cases/versions.md#{project.lower()}")
        return "blocked", f"{name}: could not check ({type(error).__name__}: {error})"
    return "passed", name


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    if not __debug__:
        raise SystemExit("Assertions are disabled. Run without -O or PYTHONOPTIMIZE.")
    with open("cases.csv", encoding="utf-8", newline="") as source:
        cases = [row for row in csv.DictReader(source) if row["language"] == "Python"]
    if not cases or sorted(Path(r["test"]) for r in cases) != sorted(Path("cases").glob("*.py")):
        raise SystemExit("Python cases and cases.csv disagree. Check your copy.")
    results = {key: [] for key in ("failed", "blocked", "passed", "absent")}
    for row in cases:
        status, detail = check(row)
        results[status].append(detail)
    failed, blocked, passed, absent = results.values()
    print(*failed, *blocked, "Passed: " + (", ".join(passed) or "none"),
          "Not installed: " + (", ".join(sorted(set(absent))) or "none"), sep="\n")
    print(f"Of {len(cases)} checks, {len(failed)} failed, {len(passed)} passed, "
          f"{len(absent)} not installed, {len(blocked)} could not check.")
    print("A pass covers only the tested inputs. A failure may differ from the published example.")
    if blocked or len(absent) == len(cases):
        if blocked:
            print("Exit 2: some checks could not run. Check the errors above and the dependencies in each test header.")
        else:
            print("Exit 2: none of the listed libraries are installed. Run again in the Python environment you use for research.")
        print("See cases/versions.md for requirements and individual test commands.")
        sys.exit(2)
    sys.exit(int(bool(failed)))
