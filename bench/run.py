"""Run from the root with W pointing to the case environments and scicheck."""
import csv
import importlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
WORK = Path(os.environ["W"])


def size(x):
    return sum(map(size, x)) if isinstance(x, (tuple, list)) else 1


def report(x, actual, reference):
    print("PAIR", json.dumps([repr(x), size(x), float(actual), float(reference)]), flush=True)


def hypothesis_run(arm, stem, index):
    from hypothesis import given, seed, settings, HealthCheck
    import compare

    module = importlib.import_module("same_" + re.sub(r"^\d-", "", stem).replace("-", "_"))
    test = module.test_rule
    inner = test.hypothesis.inner_test
    if arm.startswith("natural"):
        from natural import NATURAL

        @given(NATURAL[stem])
        def test(values):
            args = {k: v if k in ("group", "unit") else eval(v, {"__builtins__": {"float": float}})
                    for k, v in values.items()}
            if "n" not in inner.__code__.co_varnames:
                del args["n"]
            if "group" in args:
                inner((args["group"], args["weights"], args["values"]))
            else:
                inner(**args)

    first = last = None

    def observe(a, b, rtol=0):
        nonlocal first, last
        if compare.close(a, b, rtol):
            return True
        local = sys._getframe(1).f_locals
        last = tuple(local[k] for k in inner.__code__.co_varnames[:inner.__code__.co_argcount]), a, b
        if first is None:
            first = last
            report(*first)
        return False

    module.close = observe
    extra = dict(max_examples=10**9, suppress_health_check=list(HealthCheck)) if arm.endswith("30s") else {}
    try:
        settings(deadline=None, database=None, **extra)(seed(index)(test))()
    except AssertionError:
        if last is None:
            raise
        report(*last)
        return 1
    return 0


def gemtest_run(name):
    import pytest

    class Record:
        seen = False

        def pytest_runtest_makereport(self, item, call):
            if call.when == "call" and call.excinfo and not self.seen:
                case = item.callspec.params["mtc"]
                if not case.error and case.relation_result is False:
                    self.seen = True
                    report(case.source_input[1], case.source_output, case.followup_output)

    return pytest.main(["-q", "-s", "--tb=short", "-p", "no:cacheprovider",
                        str(HERE / f"gmt_{name}.py")], plugins=[Record()])


def run(arm, path, env, index):
    if arm == "gemtest8":
        env = f"fair/{path.stem}.{env}"
        arm = "gemtest"
    python = WORK / env / "bin/python"
    if arm == "gemtest" and "gemtest==" not in (WORK / env / "after").read_text():
        return ["unavailable", "", "", "", "", "", "", "requires pytest<9"]
    cmd = [python, Path(__file__).resolve(), arm, path.stem, str(index)]
    if arm == "scicheck":
        cmd = [WORK / "scicheck", "check", path, "--python", python, "--format", "json",
               "--log-dir", WORK / "logs", "--timeout", "120"]
    load = os.getloadavg()[0]
    start = time.monotonic()
    try:
        p = subprocess.run(cmd, capture_output=True, cwd=WORK / "runs",
                           timeout=30 if arm.endswith("30s") else 110)
        code, out, err = p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired as exc:
        code, out, err = 124, exc.stdout or b"", exc.stderr or b""
    seconds = round(time.monotonic() - start, 4)
    output = out.decode(errors="replace")
    detail = (out + err).decode(errors="replace").strip()
    first = ""
    pair = ["", "", "", ""]
    status = {0: "pass", 124: "budget" if arm.endswith("30s") else "timeout"}.get(code, "error")
    if arm == "scicheck" and code in (0, 1):
        finding = json.loads(output)["findings"][0]
        if finding["counts"]["broken"]:
            pair = [finding["example"], "", finding["actual"], finding["reference"]]
            status = "violation"
    else:
        pairs = [json.loads(v) for v in re.findall(r"PAIR (\[.*\])", output)]
        if pairs:
            first = pairs[0][0]
            pair = pairs[-1]
            if code == 1 and (arm == "gemtest" or len(pairs) == 2):
                status = "violation"
    if status in ("error", "timeout"):
        (WORK / f"{path.stem}.{env}.{arm}.{index}.log").write_text(detail)
        if "FailedHealthCheck" in detail:
            status = "health"
    else:
        detail = ""
    return [status, seconds, round(load, 2), *pair, first or detail[-450:]]


def main(arms):
    dest = HERE / ("fair.csv" if arms == ["gemtest8"] else "runs.csv")
    completed = set()
    if dest.exists():
        completed = {tuple(r[:4]) for r in csv.reader(dest.open())}
    (WORK / "runs").mkdir(exist_ok=True)
    with dest.open("a", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        if not completed:
            writer.writerow("case env arm index version status seconds load input size actual reference initial_or_error scheduling".split())
        for arm in arms:
            for path in sorted((HERE.parent / "cases").glob("*.case")):
                source = path.read_text()
                if "language: python" not in source:
                    continue
                count = 3 if arm in ("scicheck", "gemtest", "gemtest8") else 20
                for env, version in re.findall(r"^run: (\S+) (\w+)", source, re.M):
                    if arm == "gemtest8" and "gemtest==" in (WORK / env / "after").read_text():
                        continue
                    for i in range(count):
                        key = (path.stem, env, arm, str(i))
                        if key not in completed:
                            if "HEAVY" in os.environ:
                                flags = ["--alone"] if arm.endswith("30s") else []
                                command = [os.environ["HEAVY"], *flags, "timeout", "115",
                                           sys.executable, __file__, "slot", arm, path, env, str(i)]
                                trial = subprocess.run(command, capture_output=True, timeout=3600, check=True)
                                result = json.loads(trial.stdout)
                                mode = "alone" if flags else "shared"
                                result.append("NOT ALONE" if b"NOT ALONE" in trial.stderr else mode)
                            else:
                                result = run(arm, path, env, i) + ["shared"]
                            writer.writerow([*key, version, *result])
                            file.flush()
                            print(*key, *result[:3], flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["slot"]:
        _, _, arm, path, env, i = sys.argv
        print(json.dumps(run(arm, Path(path), env, int(i))))
    elif len(sys.argv) == 4 and sys.argv[-1].isdigit():
        arm, stem, i = sys.argv[1:]
        if arm == "gemtest":
            sys.exit(gemtest_run(re.sub(r"^\d-", "", stem).replace("-", "_")))
        sys.exit(hypothesis_run(arm, stem, int(i)))
    else:
        main(sys.argv[1:])
