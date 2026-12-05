# codex-exec — concurrent & asynchronous `codex` MCP server and CLI runner

Adapted from ARIS (`mcp-servers/codex-exec`, MIT; see `THIRD_PARTY_NOTICES.md`).

On the Claude Code and Antigravity hosts, skills reach Codex through either:
1. **The `codex` MCP server** (`.agents/mcp-servers/codex-exec/server.py`), exposing `codex`, `codex-sessions`, `codex-reply`, `codex-status`, `codex-wait`, and `codex-cancel` (`mcp__codex__*` on Claude Code, or `call_mcp_tool` on Antigravity).
2. **The headless & async CLI runner** (`scripts/codex_worker.py`), designed for Antigravity zero-blocking reactive background tasks (`run_command` with `WaitMsBeforeAsync: 500`) as well as detached `--async` background jobs (`poll`, `wait`, `cancel`) and isolated `--worktree` execution.

Antigravity’s CLI worker and project MCP registration return the completion status, thread ID and result path. Read that file when the answer or failure details are needed. Detached launches also return a job ID for waiting or cancellation. The Antigravity MCP registration enables this behavior with `--receipt-only`.

Both interfaces share the same state directory (`~/.codex/state/codex-exec/{threads,jobs}/`, overridable via `CODEX_EXEC_STATE_DIR`), enforce explicit `read-only` sandboxing by default so reviews never inherit `danger-full-access` from `~/.codex/config.toml`, and resume sessions strictly by exact `threadId` (`resume --last` is never used).

## Register

Requirements: `codex` on PATH and logged in (a version with `codex exec resume`); Python 3.9+; no third-party packages.

- **Claude Code (`install.sh --host claude`):** registers `.mcp.json` from `.mcp.json.example` (preserving any existing `.mcp.json`). Manual registration:

  ```bash
  claude mcp add codex -s project -- python3 "$PWD/.agents/mcp-servers/codex-exec/server.py"
  ```

- **Antigravity (`install.sh --host antigravity`):** registers the project-local plugin under `.agents/plugins/codex-reviewer/` (`plugin.json` + `mcp_config.json`) without modifying global `~/.gemini/config/mcp_config.json`. Manual global registration:

  ```bash
  agy mcp add codex -- python3 "$PWD/.agents/mcp-servers/codex-exec/server.py" --receipt-only
  ```

## MCP Tools & Asynchronous Execution

Deep reviews at `high` / `xhigh` effort or parallel split reviews can run 10–30+ minutes. The MCP server handles `tools/call` requests concurrently on worker threads and supports both synchronous calls and non-blocking async jobs:

| Tool | Purpose |
|---|---|
| `codex` | Start a new Codex session (`sandbox: "read-only"` default; accepts `prompt`, `promptFile`, `model`, `config`, `sandbox`, `cwd`, `worktree`, `taskId`, `async`). Synchronous calls return `{status, threadId, summaryFile}` with `--receipt-only` and `{threadId, content}` otherwise; `async: true` returns `{jobId, status, threadId, summaryFile}` immediately. |
| `codex-sessions` | List saved worker and MCP threads for the specified project or worktree (`cwd`, default current directory). Returns `threadId`, last recorded `taskId` and `updatedAt`, newest first (`limit` defaults to 20). |
| `codex-reply` | Continue an existing thread by exact `threadId`, preserving saved `model`, `config`, `sandbox`, and worktree `cwd`. Supports `promptFile` and `async: true`. |
| `codex-status` | Non-blocking check for one `jobId` (with dead-worker reconciliation) or list of recent async jobs when `jobId` is omitted. |
| `codex-wait` | Wait up to `timeoutSeconds` (default `60`, max `600`) for one `jobId` or parallel `jobIds: [...]`. Returns `{status: "running", timedOut: true}` cleanly if still running so bounded waits never trigger hard MCP timeouts. |
| `codex-cancel` | Terminate a running async `jobId` cleanly (`SIGTERM` → `SIGKILL`) and record `status: "cancelled"`. |

## Antigravity CLI Orchestration (`scripts/codex_worker.py`)

On Antigravity, dispatching `scripts/codex_worker.py` via `run_command` (`WaitMsBeforeAsync: 500`, `NotificationTimeoutSeconds: 600`) keeps the main turn non-blocking and wakes the agent reactively when Codex finishes—with zero polling:

```bash
# 1. Reactive background review on Antigravity (recommended with WaitMsBeforeAsync: 500)
python3 "$RESEARCH_ROOT/scripts/codex_worker.py" run \
  --mode review --cwd /abs/path/to/project --task-id round1-audit \
  --spec /abs/path/to/project/.codex-tasks/round1-audit-spec.md

# 2. Detached daemon mode (--async) + non-blocking poll / batch wait / cancel
python3 "$RESEARCH_ROOT/scripts/codex_worker.py" run \
  --mode review --async --cwd /abs/path/to/project --task-id split-b \
  --spec /abs/path/to/project/.codex-tasks/split-b-spec.md
python3 "$RESEARCH_ROOT/scripts/codex_worker.py" poll --job-id <JOB_ID>
python3 "$RESEARCH_ROOT/scripts/codex_worker.py" wait --job-id <JOB_A> --job-id <JOB_B> --timeout 300
python3 "$RESEARCH_ROOT/scripts/codex_worker.py" cancel --job-id <JOB_ID>

# 3. Exact-UUID follow-up & isolated parallel worktrees (--mode code --worktree)
python3 "$RESEARCH_ROOT/scripts/codex_worker.py" sessions --cwd /abs/path/to/project
python3 "$RESEARCH_ROOT/scripts/codex_worker.py" resume --thread-id <THREAD_ID> --spec <followup.md>
python3 "$RESEARCH_ROOT/scripts/codex_worker.py" diff-worktree --thread-id <THREAD_ID>
python3 "$RESEARCH_ROOT/scripts/codex_worker.py" apply-worktree --thread-id <THREAD_ID> --cleanup
```

After restarting Antigravity, select the intended thread from the project list. The `resume` command also accepts an exact native Codex session ID when its local rollout is available. The existing `reply` command remains an alias.

## Argument Mapping

| Argument | `codex exec` invocation |
|---|---|
| `prompt` / `promptFile` / `--spec` | Piped as UTF-8 on `stdin` (no shell quoting or argv length limits) |
| `sandbox` (default `"read-only"`) | `--sandbox MODE` on `run`, `-c sandbox_mode="MODE"` on `resume` |
| `model` | `-m MODEL` (defaults to `REVIEWER_MODEL` / `.tools/reviewer.json` in `review` mode) |
| `config` `{"model_reasoning_effort": "xhigh"}` | `-c model_reasoning_effort="xhigh"` |
| `cwd` | `--cd DIR` on `run`; subprocess `cwd` (`actual_cwd`) on `resume` |
| `worktree: true` / `--worktree` | `--worktree` on `run`; resolves isolated worktree path from `~/.codex/sessions/` |

Debugging: `CODEX_EXEC_DEBUG_LOG=/path/to/log` records MCP requests and exact `codex exec` invocations; `CODEX_BIN` overrides the `codex` binary path.
