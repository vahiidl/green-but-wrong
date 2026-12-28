"""Restore a submission, or compare all published submissions with runs.csv."""
from concurrent.futures import ThreadPoolExecutor
import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def records():
    with open("runs.csv") as f:
        return list(csv.DictReader(f))


def restore(row, dest):
    path = Path(row["record"])
    data = json.loads(path.read_text())
    if data.get("availability"):
        raise SystemExit(data["availability"])
    code = "".join(data["final_file"]) if "final_file" in data else path.with_suffix(".py.txt").read_text()
    decisions = [row["remark"]]
    for node, value in data["verdicts"].items():
        if value in ("check-catch", "check-wrong"):
            label = data["review"][node].split(".")[0].lower()
            decisions.append(label + "\t" + json.dumps(node))
    dest.mkdir()
    (dest / "test_new.py").write_text(code)
    (dest / "decisions.tsv").write_text("\n".join(decisions) + "\n")
    return data["verdicts"]


def check(row, work, folder):
    name = Path(row["record"])
    dest = folder / (name.parent.name + "-" + name.stem)
    verdicts = restore(row, dest)
    task = name.stem.split("-")[0]
    run = subprocess.run([work / "writing", "score", work / "env", dest, task],
                         capture_output=True, text=True)
    old, new = row["affected"], row["repaired"]
    expected = (f"{dest} affected={old},{old} repaired={new},{new} xfail={row['xfail']} "
                f"{row['group']} remark={row['remark']} wrong={row['wrong']}")
    items = "".join(f"{value}\t{json.dumps(node)}\n" for node, value in verdicts.items())
    if run.returncode or not run.stderr.startswith(expected + "\n") or run.stdout != items:
        print(f"{name} mismatch. Expected {expected}\nGot {run.stderr}", file=sys.stderr)
        return False
    return True


def replay(work):
    rows = records()
    files = [r for r in rows if r["available"] == "yes"]
    if len(rows) != 63 or len(files) != 58 or len({r["record"] for r in rows}) != len(rows):
        raise SystemExit("Expected 63 distinct records including 58 published test files")
    work.mkdir(parents=True, exist_ok=True)
    subprocess.run(["blood", "build", "-o", work / "writing"], check=True)
    env = work / "env"
    if not (env / "ready").exists():
        env.mkdir()
        subprocess.run(["./setup", env, "all"], check=True)
        (env / "ready").touch()
    folder = Path(tempfile.mkdtemp(dir=work))
    print(f"Replay logs in {folder}", flush=True)
    with ThreadPoolExecutor(max_workers=6) as pool:
        matched = sum(pool.map(lambda row: check(row, work, folder), files))
    print(f"{matched} of {len(files)} published files matched. {len(rows)-len(files)} totals only.")
    return int(matched != len(files))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Use replay.py --all WORK or replay.py RECORD_WITHOUT_SUFFIX DEST")
    if sys.argv[1] == "--all":
        sys.exit(replay(Path(sys.argv[2]).resolve()))
    row, = [r for r in records() if r["record"] == sys.argv[1] + ".json"]
    restore(row, Path(sys.argv[2]))
