"""One Claude Code session. Use private scratch for the destination."""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

from collect import DESCRIPTIONS, TOOLS, action, request, timeout

MODEL = "claude-opus-5-6"
NAMES = ["mcp__writing__" + t["name"] for t in TOOLS]


def bridge(msg, send, run):
    req = msg["request"]
    if req["subtype"] != "mcp_message" or req["server_name"] != "writing":
        raise RuntimeError("Unexpected client request")
    body = req["message"]
    method = body["method"]
    if method == "initialize":
        result = dict(protocolVersion=body["params"]["protocolVersion"], capabilities={"tools": {}},
                      serverInfo={"name": "writing", "version": "1"})
    elif method == "tools/list":
        result = dict(tools=[{k: t[k] for k in ("name", "description", "inputSchema")} for t in TOOLS])
    elif method == "notifications/initialized":
        result = {}
    elif method == "tools/call" and run:
        result = dict(content=[dict(type="text", text=run(body["params"]))])
    else:
        raise RuntimeError("Unexpected action")
    packet = dict(jsonrpc="2.0", id=body.get("id"), result=result)
    send(type="control_response", response=dict(subtype="success", request_id=msg["request_id"],
                                               response=dict(mcp_response=packet)))


def client(temp):
    home = Path(temp)
    work, cfg = home / "empty", home / "config"
    work.mkdir()
    cfg.mkdir()
    # The client alone can use its existing local login. No profile is imported.
    auth = Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")) / ".credentials.json"
    (cfg / ".credentials.json").symlink_to(auth)
    env = dict(PATH="/usr/bin:/bin", HOME=temp, TMPDIR=temp, CLAUDE_CONFIG_DIR=str(cfg), LANG="C.UTF-8",
               CLAUDE_CODE_SKIP_PROFILE="1", CLAUDE_CODE_DISABLE_AUTO_MEMORY="1",
               CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1", ENABLE_TOOL_SEARCH="false",
               CLAUDE_CODE_DISABLE_BACKGROUND_TASKS="1", CLAUDE_CODE_DISABLE_CLAUDE_MDS="1",
               CLAUDE_CODE_DISABLE_FEEDBACK_SURVEY="1")
    plugins = {f"cc-plugin-{name}@builtin": False for name in
               ("agents-md", "privacy", "plugin-authoring", "flag-gate", "flag", "verbs")}
    settings = json.dumps(dict(disableAllHooks=True, autoMemoryEnabled=False,
                               permissions=dict(allow=NAMES), enabledPlugins=plugins))
    mcp = json.dumps({"mcpServers": {"writing": {"type": "sdk", "name": "writing"}}})
    cmd = ["claude", "-p", "--model", MODEL, "--effort", "high", "--safe-mode", "--tools", "",
           "--strict-mcp-config", "--mcp-config", mcp, "--disable-slash-commands", "--setting-sources", "",
           "--settings", settings, "--no-session-persistence", "--system-prompt", "Answer the request.",
           "--input-format", "stream-json", "--output-format", "stream-json", "--verbose",
           "--system-prompt-snapshot", "off"]
    return subprocess.Popen(cmd, cwd=work, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, text=True)


def session(server, binary, envs, folder, task, arm, stats):
    def send(**v):
        print(json.dumps(v), file=server.stdin, flush=True)

    def control(subtype, **kwargs):
        send(type="control_request", request_id=subtype, request=dict(subtype=subtype, **kwargs))
        for line in server.stdout:
            msg = json.loads(line)
            if msg["type"] == "control_request":
                bridge(msg, send, None)
            elif msg["type"] == "control_response":
                p = msg["response"]
                if p["request_id"] != subtype or p["subtype"] != "success":
                    raise RuntimeError("Client check failed")
                return p["response"]
        raise RuntimeError("Client stopped")

    if control("initialize", sdkMcpServers=["writing"])["commands"]:
        raise RuntimeError("Commands enabled")
    for _ in range(20):
        time.sleep(.2)
        servers = control("mcp_status")["mcpServers"]
        if len(servers) == 1 and servers[0]["status"] == "connected" and servers[0]["name"] == "writing":
            break
    else:
        raise RuntimeError("Tools unavailable")
    ctx = control("get_context_usage")
    if (ctx["model"] != MODEL or ctx["memoryFiles"] or ctx["agents"] or ctx["toolSearch"]["enabled"]
            or sorted(t["name"] for t in ctx["mcpTools"]) != NAMES
            or any(t["name"] not in ("System prompt", "MCP tools", "Messages", "Autocompact buffer", "Free space")
                   for t in ctx["categories"])):
        raise RuntimeError("Extra context or wrong model")
    if arm == "preflight":
        return "ready"
    prompt = request(task, arm)
    if arm == "plain" and task in DESCRIPTIONS and prompt != json.loads(Path(f"replies/{task}-{arm}.json").read_text())["request"]:
        raise RuntimeError("Request changed")
    (folder / "request").write_text(prompt)
    send(type="user", message=dict(role="user", content=prompt), parent_tool_use_id=None)
    ready = False
    messages = []
    for line in server.stdout:
        msg = json.loads(line)
        if msg["type"] == "system" and msg["subtype"] == "init":
            # The built-in safety component is not a callable tool or a user plugin.
            extras = [p for p in msg.get("plugins", []) if (p.get("path"), p.get("name")) !=
                      ("builtin", "cc-plugin-sec-default")]
            if sorted(msg["tools"]) != NAMES or msg["model"] != MODEL or msg.get("skills") or extras:
                stats["init"] = dict(expectedTools=sorted(msg["tools"]) == NAMES, model=msg["model"] == MODEL,
                                     skills=len(msg.get("skills", [])), plugins=len(msg.get("plugins", [])))
                raise RuntimeError("Session changed")
            ready = True
        elif msg["type"] == "control_request":
            if not ready:
                raise RuntimeError("Unconfirmed session")
            bridge(msg, send, lambda p: action(dict(tool=p["name"], arguments=p["arguments"]),
                                               binary, envs, folder, task))
        elif msg["type"] == "assistant" and not msg.get("error"):
            for item in msg["message"]["content"]:
                if item["type"] == "text":
                    messages.append(["commentary", item["text"]])
        elif msg["type"] == "result":
            u = msg["usage"]
            read, write = u["cache_read_input_tokens"], u["cache_creation_input_tokens"]
            inp, out = u["input_tokens"] + read + write, u["output_tokens"]
            stats["usage"] = dict(totalTokens=inp + out, inputTokens=inp, cachedInputTokens=read,
                                  cacheWriteInputTokens=write, outputTokens=out)
            if msg["is_error"]:
                return "interrupted" if messages or out else "no answer"
            if messages and messages[-1][1] == msg["result"]:
                messages.pop()
            messages.append(["final_answer", msg["result"]])
            with (folder / "messages.jsonl").open("w") as log:
                for m in messages:
                    print(json.dumps(m), file=log)
            if not ready or set(msg["modelUsage"]) != {MODEL}:
                raise RuntimeError("Unconfirmed model")
            return "completed"
    raise RuntimeError("Client stopped")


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
            with client(temp) as server:
                try:
                    stats["status"] = session(server, binary, envs, folder, task, arm, stats)
                finally:
                    server.kill()
    except TimeoutError:
        stats["status"] = "timeout"
    finally:
        signal.alarm(0)
        stats["seconds"] = round(time.monotonic() - begin, 2)
        (folder / "stats.json").write_text(json.dumps(stats))
    if stats["status"] not in ("ready", "completed"):
        sys.exit(1)
