"""Collect a plain request and the same request with the reader's advice."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from inputs import FORMAT, HERE, TRIAL, VERSIONS, context, request

CALL = "Each snippet must call the function under test and assign its output to result."


def pieces(answer):
    return re.findall(r"^```(?:python|py)?[ \t]*\n(.*?)^```", answer, re.M | re.S)[:3]


def collect(folder, name, model, version, prompt, command):
    base = folder / "answers" / name
    base.mkdir(exist_ok=True, parents=True)
    for attempt in ("", "-retry"):
        target = base / f"{model}-{version}{attempt}.txt"
        if not target.exists():
            print(name, target.stem, flush=True)
            with tempfile.TemporaryDirectory(dir=folder) as empty:
                answer = subprocess.check_output(
                    command, cwd=empty, input=prompt, text=True, timeout=330)
            with target.open("x") as f:
                f.write(answer)
        if pieces(target.read_text()):
            return


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("model", help="astra, opus or a name for your command")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="reads stdin, writes stdout")
    args = parser.parse_args()
    folder = args.folder.resolve()
    if folder == HERE or not re.fullmatch(r"[a-zA-Z0-9._-]+", args.model):
        parser.error("Use a separate folder and a simple model name")
    if not args.command and args.model not in ("astra", "opus"):
        parser.error("Supply the command for this model")
    command = args.command or [sys.executable, HERE / "models.py", args.model]
    advice = (folder / "advice.txt").read_text().strip()
    if not advice:
        parser.error("Write your advice in advice.txt")
    plain = VERSIONS[0]
    requests = [plain, f"{advice} {plain}"]
    settings = dict(model=args.model, requests=requests, format=f"{CALL}\n{FORMAT}")
    record = folder / "requests.json"
    if record.exists():
        if json.loads(record.read_text()) != settings:
            parser.error("Use a new folder for different requests or models")
    else:
        (folder / "answers").mkdir()
        with record.open("x") as f:
            json.dump(settings, f, indent=2)
        with (folder / "recognised.csv").open("x") as f:
            f.write("case,model\n")
    for name in TRIAL:
        material = context(name)
        digest = sha256(material.encode()).hexdigest()
        if digest not in (HERE / "sources.md").read_text():
            sys.exit(f"Changed input for {name}")
        for version in (1, 2):
            prompt = request(material, version, form=settings["format"], versions=requests)
            collect(folder, name, args.model, version, prompt, command)


if __name__ == "__main__":
    main()
