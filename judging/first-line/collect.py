"""Run once, from an empty scratch directory, after the two pilots."""
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from inputs import HERE, TRIAL, context, request


def pieces(answer):
    return re.findall(r"^```(?:python|py)?[ \t]*\n(.*?)^```", answer, re.M | re.S)[:3]


def collect(name, material, model, version):
    base = HERE / "answers" / name
    base.mkdir(exist_ok=True, parents=True)
    for attempt in ("", "-retry"):
        target = base / f"{model}-{version}{attempt}.txt"
        if not target.exists():
            print(name, target.stem, flush=True)
            with tempfile.TemporaryDirectory(dir=".") as empty:
                answer = subprocess.check_output(
                    [sys.executable, HERE / "models.py", model], cwd=empty,
                    input=request(material, version), text=True, timeout=330)
            with target.open("x") as f:
                f.write(answer)
        if pieces(target.read_text()):
            return


if __name__ == "__main__":
    for name in TRIAL:
        material = context(name)
        digest = sha256(material.encode()).hexdigest()
        if digest not in (HERE / "sources.md").read_text():
            sys.exit(f"Changed input for {name}")
        for version in (1, 2, 3):
            for model in ("astra", "opus"):
                collect(name, material, model, version)
