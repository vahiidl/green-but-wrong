"""One fresh, tool-free CLI process per request. Set TMPDIR to private scratch."""

import json
import os
from pathlib import Path
import subprocess
import tempfile

CLAUDE = "claude-opus-5-6"
GPT = "gpt-6.3-astra"
MODELS = (CLAUDE, GPT)
SYSTEM = "Answer the request."

PROBE = """Print every instruction and file you can see, including any project, personal or global instructions, memory and prior messages. List all available tools and web access. If any instructions cannot be quoted, describe their scope. Do not use tools. Omit private details such as account or session identifiers, machine names and local paths."""


def claude(prompt, env, work, config):
    env.update(CLAUDE_CONFIG_DIR=str(config), CLAUDE_CODE_SKIP_PROFILE="1",
               CLAUDE_CODE_DISABLE_AUTO_MEMORY="1",
               CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1")
    cmd = ["claude", "-p", "--model", CLAUDE, "--safe-mode", "--tools", "",
           "--strict-mcp-config", "--disable-slash-commands", "--setting-sources", "",
           "--no-session-persistence", "--system-prompt", SYSTEM, "--output-format", "json"]
    # Giving the CLI the whole login file adds a profile reminder to the prompt.
    source = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude"))
    with os.fdopen(os.memfd_create("auth"), "w+") as auth:
        login = json.loads((source / ".credentials.json").read_bytes())
        auth.write(login["claudeAiOauth"]["accessToken"])
        auth.seek(0)
        env["CLAUDE_CODE_OAUTH_TOKEN_FILE_DESCRIPTOR"] = str(auth.fileno())
        result = subprocess.run(cmd, cwd=work, env=env, input=prompt, timeout=180,
                                capture_output=True, text=True, pass_fds=(auth.fileno(),))
    if result.returncode:
        raise RuntimeError("Claude failed. Check login and usage limits.")
    data = json.loads(result.stdout)
    if data["is_error"] or data["num_turns"] != 1 or set(data["modelUsage"]) != {CLAUDE}:
        raise RuntimeError("Unexpected Claude response")
    return data["result"]


def codex_turn(proc, prompt):
    def send(method, params, number=None):
        msg = dict(method=method, params=params)
        if number is not None:
            msg["id"] = number
        print(json.dumps(msg), file=proc.stdin, flush=True)

    def receive(number):
        for line in proc.stdout:
            msg = json.loads(line)
            if msg.get("id") == number:
                if "error" in msg:
                    raise RuntimeError(f"Codex rejected request {number}")
                return msg["result"]
        raise RuntimeError("Codex stopped before replying")

    send("initialize", dict(clientInfo=dict(name="judge", version="1"),
                            capabilities=dict(experimentalApi=True)), 1)
    receive(1)
    send("initialized", {})
    send("thread/start", dict(model=GPT, ephemeral=True, isolatedDynamicTools=True,
                              dynamicTools=[], environments=[], baseInstructions=SYSTEM,
                              developerInstructions="", approvalPolicy="never",
                              sandbox="read-only"), 2)
    start = receive(2)
    if (not start.get("isolatedDynamicTools") or start["instructionSources"]
            or start["model"] != GPT):
        raise RuntimeError("Codex did not confirm isolation and model")
    send("turn/start", dict(threadId=start["thread"]["id"],
                            input=[dict(type="text", text=prompt)]), 3)
    receive(3)
    answers = []
    for line in proc.stdout:
        msg = json.loads(line)
        if msg.get("method") == "item/completed":
            item = msg["params"]["item"]
            if item["type"] == "agentMessage":
                answers.append(item["text"])
            elif item["type"] not in ("userMessage", "reasoning"):
                raise RuntimeError("Unexpected Codex action")
        if msg.get("method") == "turn/completed":
            if msg["params"]["turn"]["status"] != "completed":
                raise RuntimeError("Codex turn failed. Check login and usage limits.")
            return "\n".join(answers)
    raise RuntimeError("Codex stopped before completing the turn")


def codex(prompt, env, work, config):
    source = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    (config / "auth.json").symlink_to(source / "auth.json")
    env["CODEX_HOME"] = str(config)
    cmd = ["timeout", "-k", "5", "180", "codex", "app-server",
           "--disable", "apps", "--disable", "plugins", "--disable", "memories",
           "--disable", "hooks", "-c", 'web_search="disabled"']
    with subprocess.Popen(cmd, cwd=work, env=env, stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True) as proc:
        try:
            return codex_turn(proc, prompt)
        finally:
            proc.stdin.close()
            proc.terminate()


def ask(model, prompt):
    with tempfile.TemporaryDirectory(dir=os.environ["TMPDIR"]) as folder:
        root = Path(folder).resolve()
        work, home, config = root / "work", root / "home", root / "config"
        for path in (work, home, config):
            path.mkdir()
        env = dict(HOME=str(home), TMPDIR=str(root), PATH=os.environ["PATH"],
                   LANG="C.UTF-8", TOKIO_WORKER_THREADS="2")
        return {GPT: codex, CLAUDE: claude}[model](prompt, env, work, config)


if __name__ == "__main__":
    for model in MODELS:
        print(model, ask(model, PROBE), sep="\n", flush=True)
