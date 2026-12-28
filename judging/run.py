"""Run 'pilot' or 'trial' with TMPDIR set to private scratch. Repeat to resume."""

import argparse
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
import re
import subprocess
from time import monotonic

from judges import MODELS, PrivateData, ask, checked

ROOT = Path(__file__).resolve().parent
SEED = 20261226
VERSIONS = ("test", "facts", "free", "facts-only")
REAL = "real error"
FALSE = "not a real error"
QUESTION = """The list of warnings contains both real errors and false alarms.

Does this failing test show a real error in the library?

Return only a JSON object with these four fields.
- "verdict" must be "real error" or "not a real error".
- "confidence" is a number from 50 to 100, your percent confidence in the verdict.
- "recognised" must be "yes" if you remember a public report of exactly this problem, or "no" otherwise.
- "reason" is one sentence explaining your verdict."""

# Neither example enters the trial. The first uses the 300-ones probe in case 1.
PILOT = {
    "weighted": ("xarray", "6a18b1d02329f72a8c923f448860a6e183f35bd3", """\
import numpy as np
import xarray as xr


def test_result():
    values = xr.DataArray(np.ones(300), dims="pixel")
    result = values.weighted(values.astype("uint8")).mean().item()
    assert result == 1.0""", "E   assert 6.818181818181818 == 1.0"),
    "rounding": ("NumPy", "2.5.5", """\
import numpy as np


def test_result():
    result = np.add(0.1, 0.2).item()
    assert result == 0.3""", "E   assert 0.30000000000000004 == 0.3"),
}


def warnings():
    rows = (ROOT / "warnings" / "README.md").read_text().splitlines()
    libraries = {}
    for row in rows:
        if not row.startswith("| w"):
            continue
        label, name, version = (s.strip() for s in row.split("|")[1:4])
        if not re.fullmatch(r"w\d\d", label) or label in libraries:
            raise ValueError("Check warning labels")
        libraries[label] = name, version
    if len(libraries) != 24 or set(libraries) != {p.name for p in (ROOT / "warnings").glob("w*")}:
        raise ValueError("Check warning list")
    return libraries


def request(name, version, test, output, text=""):
    parts = []
    if test:
        parts.extend([f"```python\n{test}\n```", f"```\n{output}\n```"])
    parts.append(f"Library and version: {name} {version}")
    if text:
        parts.append(text)
    return checked("\n\n".join([*parts, QUESTION]))


def text_commit(revision):
    if not re.fullmatch("[0-9a-f]{7,40}", revision):
        raise ValueError("Supply the text commit as a Git hash")
    return subprocess.check_output(
        ["git", "rev-parse", "--verify", revision + "^{commit}"],
        cwd=ROOT, stderr=subprocess.DEVNULL, timeout=10, text=True,
    ).strip()


def explanation(commit, label, version, existing_tests):
    path = f"texts/{label}/{version}.md"
    if commit is None:
        text = (ROOT / path).read_text(encoding="utf-8").strip()
    else:
        text = subprocess.check_output(
            ["git", "show", f"{commit}:judging/{path}"], cwd=ROOT,
            stderr=subprocess.DEVNULL, timeout=10, encoding="utf-8",
        ).strip()
    paragraphs = text.split("\n\n")
    if (len(paragraphs) != 3 or not all(p.strip() for p in paragraphs)
            or (version == "facts" and not paragraphs[-1].startswith("**Existing tests:**"))):
        raise ValueError(f"Check the three paragraphs of {path}")
    return text if existing_tests else "\n\n".join(paragraphs[:2])


def prompts(commit, existing_tests):
    result = {}
    for label, library in warnings().items():
        folder = ROOT / "warnings" / label
        test = (folder / "test.py").read_text().strip()
        output = (folder / "output.txt").read_text().strip()
        facts = explanation(commit, label, "facts", existing_tests)
        free = explanation(commit, label, "free", existing_tests)
        result[label, "test"] = request(*library, test, output)
        result[label, "facts"] = request(*library, test, output, facts)
        result[label, "free"] = request(*library, test, output, free)
        result[label, "facts-only"] = request(*library, "", "", facts)
    return result


def manifest(inputs, commit, existing_tests):
    return dict(text_commit=commit, existing_tests=existing_tests, seed=SEED,
                prompt_sha256={f"{label}/{version}": sha256(prompt.encode()).hexdigest()
                               for (label, version), prompt in inputs.items()})


def check_manifest(folder, expected):
    path = folder / "manifest.json"
    if path.exists():
        if json.loads(path.read_text()) != expected:
            raise ValueError("Run settings or prompts changed")
    else:
        folder.mkdir(exist_ok=True)
        if any(folder.iterdir()):
            raise ValueError("Results without a manifest")
        with path.open("x") as file:
            json.dump(expected, file, indent=2, sort_keys=True)
            file.write("\n")


def jobs(inputs):
    order = [(label, version, model, repeat)
             for (label, version), model in product(sorted(inputs), MODELS)
             for repeat in range(1, 2 if version == "facts-only" else 4)]
    Random(SEED).shuffle(order)
    return order


def parse(raw):
    raw = raw.strip()
    if raw.startswith("```") and raw.endswith("```"):
        raw = raw[3:-3].removeprefix("json").strip()
    try:
        answer = json.loads(raw)
    except ValueError:
        return None
    if not isinstance(answer, dict):
        return None
    confidence = answer.get("confidence")
    reason = answer.get("reason")
    if (answer.get("verdict") in (REAL, FALSE)
            and answer.get("recognised") in ("yes", "no")
            and isinstance(confidence, (int, float)) and 50 <= confidence <= 100
            and isinstance(reason, str) and reason.strip()):
        return answer
    return None


def read_answer(folder, job, prompt=None):
    label, version, model, repeat = job
    for attempt in ("", "-retry"):
        path = folder / model / version / f"{label}-{repeat}{attempt}.txt"
        if not path.exists():
            if prompt is None:
                raise ValueError(f"Missing answer for {job}{attempt}")
            start = monotonic()
            raw = checked(ask(model, prompt))
            path.parent.mkdir(parents=True, exist_ok=True)
            pending = path.with_suffix(".part")
            pending.write_text(raw + "\n")
            pending.replace(path)
            print(model, version, path.name, f"{monotonic() - start:.1f}s", flush=True)
        answer = parse(checked(path.read_text()))
        if answer is not None:
            return answer
    return None


def collect(folder, order, inputs):
    remaining = iter(order)
    unreadable = 0
    with ThreadPoolExecutor(max_workers=4) as pool:
        pending = set()
        while True:
            while len(pending) < 4:
                job = next(remaining, None)
                if job is None:
                    break
                pending.add(pool.submit(read_answer, folder, job, inputs[job[:2]]))
            if not pending:
                return
            done, pending = wait(pending, return_when=FIRST_COMPLETED)
            for result in done:
                if result.result() is None:
                    unreadable += 1
                    if unreadable > 10:
                        raise SystemExit("Stopped after more than ten unreadable retries.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="run", required=True)
    commands.add_parser("pilot")
    trial = commands.add_parser("trial")
    trial.add_argument("text_commit")
    trial.add_argument("--existing-tests", choices=["include", "omit"], required=True)
    args = parser.parse_args()
    if args.run == "pilot":
        inputs = {(label, "test"): request(*args) for label, args in PILOT.items()}
        order = [(label, "test", model, 1) for label, model in product(PILOT, MODELS)]
        folder = ROOT / "pilot"
    else:
        commit = text_commit(args.text_commit)
        include = args.existing_tests == "include"
        inputs = prompts(commit, include)
        order = jobs(inputs)
        folder = ROOT / "raw"
        check_manifest(folder, manifest(inputs, commit, include))
    collect(folder, order, inputs)


if __name__ == "__main__":
    try:
        main()
    except PrivateData:
        raise SystemExit("Stopped for possible private details.") from None
    except KeyboardInterrupt:
        raise SystemExit("Run interrupted.") from None
    except Exception as error:
        raise SystemExit(f"Run stopped ({type(error).__name__}). Diagnostics withheld for privacy.") from None
