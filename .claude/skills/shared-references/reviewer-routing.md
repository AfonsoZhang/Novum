# Reviewer routing on interactive research hosts

Use the identity of the application executing the skill. Claude Code uses
`CLAUDE.md`, Codex uses `AGENTS.md`, and Antigravity uses `GEMINI.md`.
The skill installation order and the names of available MCP tools do not select
the host.

Reviewer selection belongs to the calling session. A subagent or external
Codex thread that receives the review assignment performs it directly and
returns its findings. In the standalone API runtime, its configured review
session already holds that assignment.

## Select a reviewer

1. For an authorized review, dispatch a fresh, read-only subagent on the current
   host. Supply the review question and primary artifact paths or permitted
   excerpts. Ask for the affected claim, exact file or passage, evidence,
   severity and the smallest justified correction.
2. Codex is the optional external reviewer. Select it when the user requests
   Codex or explicitly enables it for this project via `REVIEWER_BACKEND=codex`
   or `backend: codex` in `.tools/reviewer.json`. A per-task choice overrides
   configuration. The default backend is `native`. On a Codex host, use a
   fresh Codex subagent for either choice. Ignore legacy Claude/manual routes.
3. If external Codex is unavailable or returns no usable review, record that
   outcome and dispatch the local fresh subagent. Check the status of an
   ambiguous in-flight call before retrying. If native delegation is also
   unavailable, report the check as incomplete. Record who actually reviewed
   the materials. A same-family review can supply independent-context findings.
   A specifically requested cross-family check needs evidence of different
   model families.

## Calling external Codex

Confirm authorization for any unpublished materials. Every review call runs in
an explicit `read-only` sandbox (`sandbox: "read-only"`, enforced by default in
both the MCP bridge and CLI runner so workspace files are never modified). Start
a fresh read-only thread with the project directory, review brief (`prompt` or
UTF-8 `promptFile` / `--spec`) and primary artifact paths; for a named skill
include its absolute path, and except on zero-context raw-evidence audits
(`claim-preservation.md`), include the active writing and claim policies
(`claim-preservation.md`, `abstract-and-findings.md`, `ai-tone-guardrails.md`)
in the reviewer's read list while withholding your own desired verdict. Use the
configured `REVIEWER_MODEL` and
`REVIEWER_EFFORT_DEEP` or `REVIEWER_EFFORT_REGULAR` (project keys `model`,
`effort_deep`, `effort_regular`) when provided. Use exact `threadId` via
`codex-reply` (or `codex_worker.py reply --thread-id <threadId>`) for a scoped
follow-up on that review; never use `resume --last`. A new independent audit
starts fresh.

- **Asynchronous & parallel dispatch (avoiding tool timeouts):** Deep audits at
  `high` / `xhigh` effort or parallel split reviews can run 10–30+ minutes.
  - **Via MCP (`codex` server):** pass `async: true` on `codex` or `codex-reply`
    to return `{jobId, threadId, status: "running"}` immediately, then await one
    or multiple parallel jobs (`jobId` or `jobIds`) in bounded windows via
    `codex-wait`, inspect non-blockingly via `codex-status`, or abort via
    `codex-cancel`. Always check `codex-status` on an in-flight `jobId` before
    retrying an ambiguous call.
  - **On Antigravity (`scripts/codex_worker.py`):** write the brief to a UTF-8
    spec file and launch `python3 "$RESEARCH_ROOT/scripts/codex_worker.py" run --mode review --cwd <dir> --spec <file>`
    via `run_command` (`WaitMsBeforeAsync: 500`, `NotificationTimeoutSeconds: 600`)
    for zero-polling reactive wakeup (or `--async` with `poll` / `wait` / `cancel`).
    Thread and job states share `~/.codex/state/codex-exec/` with the MCP bridge.

## Evidence and disagreements

Use [reviewer independence](reviewer-independence.md) and [review tracing](review-tracing.md)
for both routes. A full project review has [separate material and manuscript
briefs](split-review.md). Reviewers form their first judgment from the source
files without seeing the executor's interpretation or a peer verdict.
Verify each major finding against its source: separate objective factual,
numerical, denominator, citation, or format defects (adopt when verified) from
conservative claim-weakening, defensive title qualifiers, or removal of
supported analyses (reject under `claim-preservation.md`). When reviewers disagree about
a consequential claim, compare their cited passages before seeking a second
opinion. If the optional debate-hub is enabled and such a dispute remains,
use its passive evidence board with the host's fresh subagents and, when
selected, Codex. Keep other configured debate participants out of this review.
Limit rebuttals to the disputed claim. Only actual participants and returned
findings count.
