# What the judges could see

On 26 December 2026 we ran `python3 judging/judges.py` with Claude Code 2.1.358 and Codex CLI 0.180.0. This asks each judge to print every instruction and file it can see. The exact question is in `PROBE`. We read both replies. Excerpts follow.

Each request starts a new process with empty working and home directories. Only authentication goes into the fresh configuration. Neither command sets reasoning effort. Both receive “Answer the request.” The providers still supply their own system instructions. This check covers the context reported by the judges. It cannot verify hidden provider instructions.

The runner discards client diagnostics and keeps only the answer text. It checks for login credentials, local names and paths, email addresses and identifiers before saving a reply, even one it cannot parse. A match stops the run without saving or printing that reply.

## Claude Opus 5.6

An earlier check with the login file exposed a profile reminder. We switched to passing the access token alone through a file descriptor. The reminder was absent in the final check. Claude still reported the SDK identity, time guidance, the empty working directory, OS, file safety guidance, model and date.

> - **Files:** No file contents are visible, and I can't list the working directory.
> - **Project, personal or global instructions:** None are visible, such as a CLAUDE.md file.
> - **Memory:** None is visible.
> - **Prior messages:** None. Your request is the first message in this conversation.

> - **Tools:** None are available. The exception in section 3 doesn't apply, because no such tool is described.
> - **Web access:** None.

## GPT-6.3-Astra

Codex confirmed `isolatedDynamicTools` with an empty tool list and no instruction sources. The judge described general behaviour, privacy, safety and tool rules. It reported no prior messages, project or personal instructions, files or memories.

> **No callable tools are exposed to me in this conversation.**

> - **Live internet access:** Unavailable.
> - **Web search:** Unavailable.
> - **External URL retrieval:** Unavailable.
> - **Real-time information verification:** Unavailable.
