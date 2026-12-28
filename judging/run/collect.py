"""Local Codex bridge. Run one fresh session from judging/run, with all output in private scratch."""
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

MODEL = "gpt-6.3-astra"
DESCRIPTIONS = {
    "variance": "pandas Series.rolling(window).var(ddof=1) returns the variance in each window. The divisor is the number of observations minus ddof.",
    "median": "pandas DataFrameGroupBy.median() computes each group's median, excluding missing values.",
    "mean": "xarray DataArray.weighted(weights).mean() computes the weighted mean along the specified dimensions, or all dimensions by default. A zero sum of weights gives a missing result.",
    "quantile": "numpy.quantile(a, q, weights=w, method='inverted_cdf') returns the weighted sample quantile. Integer weights represent repeated observations.",
    "clip": "astropy.visualization.LinearStretch applies a linear transformation with a slope and intercept to an array of image values. Its call accepts clip and out arguments.",
    "limits": "astropy.visualization.MinMaxInterval.get_limits(values) returns the minimum and maximum of the image data for display scaling.",
}
TOOLS = [
    dict(type="function", name=name, description=description, deferLoading=False,
         inputSchema=dict(type="object", properties={"code": dict(type="string")},
                          required=["code"], additionalProperties=False))
    for name, description in [
        ("run_python", "Run a Python snippet and return the output. Use print. This does not save tests."),
        ("save_tests", "Replace test_new.py with the supplied complete Python file and run pytest on both files. The last save is your submission."),
    ]
]


def request(task, arm):
    if arm == "guide" and task in DESCRIPTIONS:
        return json.loads(Path(f"replies/{task}-guide.json").read_text())["request"]
    assert arm in ("plain", "current", "existing")
    if task in DESCRIPTIONS:
        description = DESCRIPTIONS[task]
    else:
        rows = Path("more/tasks.tsv").read_text().splitlines()
        description, = [r.split("\t")[-1] for r in rows if r.startswith(task + "\t")]
    old = Path(f"tasks/{task}.py").read_text()
    prompt = (f"Extend the tests for this function.\n\n{description}\n\n"
              f"Existing test_old.py (read only):\n\n```python\n{old}```\n\n"
              "Use save_tests for your additions in test_new.py. You can run Python. "
              "Each command starts in a fresh offline environment with the library installed. "
              "You have ten minutes. Finish with a short message about your work.")
    if arm == "current":
        guide = Path("../../docs/test-instructions.md").read_bytes()
        guide = guide[guide.index(b"# Test a numerical result"):]
        if hashlib.sha256(guide).hexdigest() != "c5409ae6da6f5dcceb5736fd86783161efcbf08ef729b326821159b14a3bbbc3":
            raise ValueError("Instructions changed since registration")
        prompt += "\n\n" + guide.decode()
    if arm == "existing":
        source = Path("../advice/requests.md").read_text()
        guide = source[source.index("## Write good tests"):source.index("  production.") + len("  production.\n")]
        if hashlib.sha256(guide.encode()).hexdigest() != "354644fa0f0dd3ed6af02db85e43f16d8f2bbe0e613d2bdaf5a528083799ae72":
            raise ValueError("Existing guide changed since registration")
        prompt += "\n\n" + guide
    return prompt


def action(call, binary, envs, folder, task):
    mode, file = {"run_python": ("python", "probe.py"), "save_tests": ("test", "test_new.py")}[call["tool"]]
    code = call["arguments"]["code"]
    if len(code.encode()) > 65536:
        return "File too large. Limit 65536 bytes."
    if mode == "test" and not (folder / "test_first.py").exists():
        (folder / "test_first.py").write_text(code)
    (folder / file).write_text(code)
    with (folder / "actions.jsonl").open("a") as log:
        print(json.dumps([mode, code]), file=log)
    run = subprocess.run([binary, mode, envs, folder, task], stdin=subprocess.DEVNULL,
                         text=True, capture_output=True)
    if run.returncode:
        if "timeout" in run.stderr:
            return "Command timed out."
        raise RuntimeError("Sandbox failed")
    out = (folder / "output").read_text(errors="replace")
    if out.startswith("bwrap:"):
        raise RuntimeError("Sandbox unavailable")
    return run.stdout + "\n" + (out if len(out) <= 12000 else out[:6000] + "\n...\n" + out[-6000:])


def session(server, binary, envs, folder, task, arm, stats):
    def send(**message):
        print(json.dumps(message), file=server.stdin, flush=True)

    def rpc(number, method, **params):
        send(id=number, method=method, params=params)
        for line in server.stdout:
            msg = json.loads(line)
            if msg.get("id") == number:
                if "error" in msg:
                    raise RuntimeError(method + " rejected")
                return msg["result"]
        raise RuntimeError("Server stopped")

    rpc(1, "initialize", clientInfo=dict(name="writing", version="1"), capabilities=dict(experimentalApi=True))
    send(method="initialized", params={})
    start = rpc(2, "thread/start", model=MODEL, allowProviderModelFallback=False, ephemeral=True,
                isolatedDynamicTools=True, dynamicTools=TOOLS, environments=[], selectedCapabilityRoots=[],
                baseInstructions="Answer the request.", developerInstructions="", approvalPolicy="never",
                sandbox="read-only", config=dict(web_search="disabled", model_reasoning_effort="high"))
    if (not start.get("isolatedDynamicTools") or start["instructionSources"] or start["model"] != MODEL
            or start["reasoningEffort"] != "high"):
        raise RuntimeError("Session settings not confirmed")
    if arm == "preflight":
        return "ready"
    prompt = request(task, arm)
    (folder / "request").write_text(prompt)
    rpc(3, "turn/start", threadId=start["thread"]["id"], input=[dict(type="text", text=prompt)], effort="high")
    for line in server.stdout:
        msg = json.loads(line)
        method, p = msg.get("method"), msg.get("params", {})
        if method == "item/tool/call":
            answer = action(p, binary, envs, folder, task)
            send(id=msg["id"], result=dict(success=True, contentItems=[dict(type="inputText", text=answer)]))
        elif "id" in msg or method == "model/rerouted":
            raise RuntimeError("Unexpected action")
        elif method == "thread/tokenUsage/updated":
            stats["usage"] = p["tokenUsage"]["total"]
        elif method == "item/completed":
            item = p["item"]
            if item["type"] == "agentMessage":
                with (folder / "messages.jsonl").open("a") as log:
                    print(json.dumps([item.get("phase"), item["text"]]), file=log)
            elif item["type"] not in ("reasoning", "userMessage", "dynamicToolCall"):
                raise RuntimeError("Unexpected item: " + item["type"])
        elif method == "turn/completed":
            return p["turn"]["status"]
    raise RuntimeError("No complete turn")


def timeout(*_):
    raise TimeoutError()


if __name__ == "__main__":
    binary, envs, dest, task, arm = sys.argv[1:]
    folder = Path(dest).resolve()
    folder.mkdir(mode=0o700)
    stats = {"status": "stopped"}
    begin = time.monotonic()
    signal.signal(signal.SIGALRM, timeout)
    signal.alarm(600)
    try:
        with tempfile.TemporaryDirectory(dir=folder) as temp:
            home = Path(temp)
            (home / "empty").mkdir()
            config = home / "config"
            config.mkdir()
            source = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
            (config / "auth.json").symlink_to(source / "auth.json")
            env = dict(PATH=os.environ["PATH"], HOME=temp, TMPDIR=temp, CODEX_HOME=str(config), LANG="C.UTF-8")
            cmd = ["codex", "app-server", "--disable", "apps", "--disable", "plugins", "--disable", "memories",
                   "--disable", "hooks", "-c", 'web_search="disabled"']
            with subprocess.Popen(cmd, cwd=home / "empty", env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, text=True) as server:
                try:
                    stats["status"] = session(server, binary, envs, folder, task, arm, stats)
                finally:
                    server.terminate()
    except TimeoutError:
        stats["status"] = "timeout"
    finally:
        signal.alarm(0)
        stats["seconds"] = round(time.monotonic() - begin, 2)
        (folder / "stats.json").write_text(json.dumps(stats) + "\n")
        print(stats)
