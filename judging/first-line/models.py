"""Collect only answer text. Run from an empty directory outside the project."""
import json
import subprocess
import sys


def opus(prompt):
    model = "claude-opus-5-6"
    p = subprocess.run([
        "claude", "-p", "--model", model, "--safe-mode", "--tools", "",
        "--system-prompt", "Answer the request.", "--no-session-persistence",
        "--disable-slash-commands", "--strict-mcp-config", "--mcp-config",
        '{"mcpServers":{}}', "--output-format", "json",
    ], input=prompt, text=True, capture_output=True, timeout=300)
    data = json.loads(p.stdout)
    if p.returncode or data["is_error"]:
        raise RuntimeError("Claude request failed")
    if not any(key.startswith(model) for key in data["modelUsage"]):
        raise RuntimeError("Unexpected Claude model")
    return data["result"]


def astra(prompt):
    model = "gpt-6.3-astra"
    with subprocess.Popen(["codex", "app-server", "--disable", "apps",
                           "--disable", "plugins", "--disable", "memories"],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, text=True) as server:
        def send(method, params, number=None):
            message = dict(method=method, params=params)
            if number is not None:
                message["id"] = number
            print(json.dumps(message), file=server.stdin, flush=True)

        def reply(number):
            for line in server.stdout:
                event = json.loads(line)
                if event.get("id") == number:
                    if "error" in event:
                        raise ValueError(event["error"]["message"])
                    return event["result"]
            raise RuntimeError("Codex stopped")

        try:
            send("initialize", dict(clientInfo=dict(name="trial", version="1"),
                                    capabilities=dict(experimentalApi=True)), 1)
            reply(1)
            send("initialized", {})
            send("thread/start", dict(model=model, ephemeral=True, environments=[],
                                      isolatedDynamicTools=True, dynamicTools=[],
                                      baseInstructions="Answer the request.",
                                      developerInstructions="Answer the request.",
                                      config=dict(web_search="disabled")), 2)
            result = reply(2)
            if not result.get("isolatedDynamicTools") or result["instructionSources"]:
                raise RuntimeError("Isolation unavailable")
            if result["model"] != model:
                raise RuntimeError("Unexpected Codex model")
            send("turn/start", dict(threadId=result["thread"]["id"],
                                    input=[dict(type="text", text=prompt)]), 3)
            reply(3)
            answer = []
            for line in server.stdout:
                event = json.loads(line)
                method = event.get("method")
                if method == "item/completed":
                    item = event["params"]["item"]
                    if item["type"] == "agentMessage":
                        answer.append(item["text"])
                    elif item["type"] not in ("reasoning", "userMessage"):
                        raise RuntimeError(item["type"])
                if method == "model/rerouted":
                    raise RuntimeError("Unexpected reroute")
                if method == "turn/completed":
                    if event["params"]["turn"]["status"] != "completed":
                        raise RuntimeError("Codex request failed")
                    return "\n".join(answer)
            raise RuntimeError("Incomplete turn")
        finally:
            server.terminate()


if __name__ == "__main__":
    print({"astra": astra, "opus": opus}[sys.argv[1]](sys.stdin.read()))
