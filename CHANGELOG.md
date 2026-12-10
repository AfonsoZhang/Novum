# Changelog

All notable changes to **Novum** (formerly Auto-Research System) are documented in this file.
Versioning follows [Semantic Versioning](https://semver.org/).

## [v1.7.1] — 2026-12-10

- Fixed project-local Antigravity registration with agy-codex 2.0. The installer now rejects `--with-agy-codex` for other hosts before writing project files.

## [v1.7.0] — 2026-12-10

### Highlights
- **Standalone `agy-codex` Plugin Decoupling & Opt-In Registration**: Extracted the external Codex MCP server, headless worker CLI, and Antigravity setup helpers (`.agents/mcp-servers/codex-exec/server.py`, `scripts/codex_worker.py`, `scripts/configure_antigravity.py`, `.mcp.json.example`) into the standalone [`agy-codex`](https://github.com/AfonsoZhang/agy-codex) repository. Kept default installs self-contained and aligned `GEMINI.md`, `config/antigravity/host.md`, `reviewer-routing.md`, `debate-hub`, and host tests.
- **CS/ML Discussion/Conclusion & Table Legibility Guardrails (`paper-writer`, `paper-polish`)**: Upgraded `section-conventions.md` to forbid `\resizebox` shrinking on wide tables (requiring `>= 7.5 pt` native font floors, `table*` promotion, wrapped headers, and `\clearpage\onecolumn\appendix` with a hyperlinked Contents table for dense two-column appendices), block invented consensus strawmen and bogus resource-scarcity premises, keep mechanism-vs-supervision attribution coherent, distinguish offline pretraining from per-pool retraining under churn, and eliminate overlap in combined `Discussion and Conclusion` sections.
- **Figure Redesign & Inset Precision Rules (`paper-figure`)**: Expanded `figure-designer` (`solution-overview.md` and `experimental-results.md`) to preserve mechanism density (concrete scoring formulas, decision thresholds, recursion/feedback arrows, modular boundaries) when simplifying diagrams, keep method colours invariant across panels with symmetric parallel arrows in insets instead of inventing merged `"both"` colours, and scale zoom-inset tick intervals and subtle minor gridlines finer than the effect size.

### Upgrade Notes
- On the v1.7.0 tag, omit `--with-agy-codex`. The installer passes an unsupported argument to the agy-codex 2.0 registrar after local setup has started. For Antigravity, install [`agy-codex`](https://github.com/AfonsoZhang/agy-codex) separately and run `agy-codex-register --project .` from the repository root after setup.

## [v1.6.1] — 2026-12-04

### Highlights
- **SHA-256 Frozen Splits & Blind Evaluation (`experiment-bridge`)**: Added `scripts/blind_eval.py` (`freeze-split`, `score`, `verify`) for JSON arrays, JSONL, and CSV datasets. Enforces sample-ID disjointness across `train`/`val`/`test`, optional group separation from test (`--group-field`), label-free `test_inputs` matched against separate `test_labels`, SHA-256 file integrity digests, aggregate-only scoring (built-in `exact_match`/`accuracy` or trusted `--scorer`), append-only locked evaluation receipts (`research/eval-receipt.json`) with repeated-evaluation warnings, and read-only receipt/code/config verification.
- **Run-Record Split-Mixing Detection (`check_run_records.py`)**: Enforced that a nonempty planned `split` matches every observed attempt for that `run_id`, and that retries agree on both `split` and `split_manifest_sha256` (including omitted vs. supplied metadata), while staying backwards-compatible with legacy records.
- **`research-gate` Blind-Eval Gate Integration**: Added `blindEval` preflight validation, automatic pairing of `research/split-manifest.json` (plan stage) with `research/eval-receipt.json` (experiment stage), and automated `blind_eval.py verify` checks during the `experiment` stage gate when `run-records` verification is enabled, covered by regression tests (`tests/test_blind_eval.py`, `tests/test_run_records.py`, `tests/test_research_gate.py`).

## [v1.6.0] — 2026-12-01

### Highlights
- **Literature-First Calibration (`RITP`) Across All Hosts**: Enforced Retrieval in the Loop across `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `shared-references/research-autonomy.md`, and `experiment-plan`. Agents now check 2–4 closest peer-reviewed target-venue comparators before recommending or asking about experimental setups (backbone/evaluator scale, cross-family independence, benchmark count, sample size, baseline/metric scope) or framing conventions, replacing uncalibrated cost/convenience A/B prompts with comparator-grounded recommendations.
- **CS/ML/NLP Manuscript Conventions, Jargon Guardrails & Limitation Filtering**: Upgraded `paper-writer` and `paper-polish` with `\normalsize` numbered display-equation rules, empirical ML/NLP Results formatting (declarative finding leads, formal `Proposition`/`Theorem` echoes in ablations, clean white `booktabs` tables with monotonic polarity arrows), inside-out Discussion balancing, selective Abstract/Title denominator rules, execution-workflow jargon stripping, and `DROP_GENERIC` filtering of external runtime/API faults in `limitation-and-risk`.
- **Restrained Top-Venue Schematic Styling & Clean Vector Export**: Expanded `paper-figure` (`figure-designer` and `structured-diagrams`) with top-venue Figure 1 and architecture colouring rules (pastel fills with dark slate text, Existing-vs-Ours figure–ground separation, cross-figure palette alignment, strict semantic non-collision reserving error-red for failures rather than beneficial pruning/short-circuiting) plus pure `#RRGGBB` hex and viewer-detached SVG-to-PDF export checks.
- **Claim-Preserving Review Context, Iterative Build-Hold & Path Hygiene**: Updated `reviewer-routing.md` to pass active claim-preservation and tone guardrails to external Codex reviews (separating verified factual/numerical defects from conservative claim-weakening), added iterative build-hold and authoritative-draft sync rules in `writing-host.md`, and repaired residual post-`v1.5.0` skill/module paths across `install.sh`, `THIRD_PARTY_NOTICES.md`, and bundled skills with automated link/path regression tests.

## [v1.5.0] — 2026-11-29

### Highlights
- **Skill Family Consolidation (38 → 17 Core Skills)**: Reorganized 38 overlapping skills into 17 orthogonal, low-redundancy core skills with zero capability or script loss. High-value sub-skills remain editable on demand under each parent skill's `modules/` directory.
- **Asynchronous Codex Orchestration (MCP & Headless CLI)**: Upgraded `codex-exec` with concurrent request handling, non-blocking async job lifecycle tools (`async: true`, `codex-status`, `codex-wait`, `codex-cancel`), and explicit `read-only` sandboxing by default; added `scripts/codex_worker.py` for zero-polling Antigravity background tasks, detached `--async` workers, exact-UUID thread continuation, and isolated Git `--worktree` slices.
- **Live Venue AI-Policy Retrieval & General Disclosure Templates**: Upgraded `paper-writer/modules/ai-use-drafter` with structured English/Chinese disclosure templates and mandatory live official CFP/publisher AI-policy lookup when a target venue is specified.
- **Novum Identity & Preserved Empirical Guardrails**: Renamed the project to **Novum** with updated banner branding while retaining all `v1.4.0` baseline-lineage, FWER multiplicity, and rebuttal-guidance checks within the consolidated skill layout.

### Skill Migration Map (v1.4.0 → v1.5.0)
| Previous Skill(s) | New Location in v1.5.0 |
|---|---|
| `brainstorming-research-ideas`, `creative-thinking-for-research` | Inlined into `research-companion` (`principles/ideation-lenses.md`) |
| `deep-research`, `nature-reader`, `benchmark-research-skill` | `research-lit` (`modules/deep-research`, `modules/paper-reader`, `modules/benchmark-research`) |
| `run-experiment`, `human-annotation-page` | `experiment-bridge` (`references/run-execution.md`, `modules/human-annotation-page`) |
| `tech-paper-template`, `benchmark-paper-template`, `good-story` | `paper-outline` (`modules/*`) |
| `intro-drafter`, `limitation-and-risk-writer`, `ai-use-drafter` | `paper-writer` (`modules/*`) |
| `nature-figure`, `figure-designer`, `drawio-reconstruction` | `paper-figure` (`modules/figure-designer`, `modules/drawio-reconstruction`) |
| `nature-ref-verifier`, `select-venue` | `citation-and-venue` (`modules/ref-verifier`, `modules/select-venue`) |
| `pre-submission-reviewer` | `research-review` (`modules/pre-submission-reviewer`) |
| `nature-response`, `rebuttal-guidance` | `rebuttal-response` (`modules/rebuttal-guidance`) |
| `nature-shared` | Folded into `shared-references/nature-shared` (no standalone skill entry) |
| `vibe-research-workflow`, `ts-paper*` | Retired (replaced by venue-agnostic `paper-outline` & `citation-and-venue`) |

## [v1.4.0] — 2026-11-23
- **Unified 3-Host Support**: First-class setup and session-aware routing for Claude Code, Codex, and Antigravity (`bash install.sh --host <claude|codex|antigravity>`).
- **`debate-hub` MCP Plugin**: Optional multi-agent independent review and topic-comparison plugin producing human decision cards.
- **Ideation & Anti-Rejection Hardening**: Added empirical ideation patterns, 4-axis collision check, Idea Card schema, baseline-lineage discovery, FWER multiplicity guardrails, anti-rejection controls (S1–S4), and upgraded `rebuttal-guidance`.
- **Visual Identity**: Added official project logo and banner.

## [v1.3.0] — 2026-11-19
- **`research-gate` Python Controller**: Disk-backed stage state machine with SHA-256-bound human approvals (topic & frozen protocol) and verbatim source-anchor verification.
- **Method-to-Code Claim Audit**: Extended `paper-claim-audit` to trace pivotal empirical method descriptions to the code and run records that produced them.

## [v1.2.0] — 2026-11-02
- **Post-Topic Autopilot (`/research-autopilot`)**: Delegates routine research decisions after human topic approval and batches resource requests.
- **Local Memory Guard**: Added Linux `systemd-run` memory caps, detached execution, and durable idempotent JSONL result tracking.

## [v1.1.0] — 2026-11-01
- **Codex Host Support**: Added shared skill build for Codex, `/research-auto`, `codex-exec` independent reviewer MCP bridge, and lightweight experiment record checks.

## [v1.0.0] — 2026-10-20
- **Initial Release**: Full CS research skill suite for Claude Code with shared evidence, citation, and research-autonomy policies.
