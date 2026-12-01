# Third-party notices

This distribution as a whole is released under CC BY-NC-SA 4.0 (see `LICENSE`).
Several components are adapted from the projects below. Their original
copyright notices and license texts are retained, either next to the component
or under `licenses/`, as those licenses require. Material originally under MIT,
Apache-2.0 or CC BY 4.0 remains available from its upstream under that license;
the modifications made here are distributed under CC BY-NC-SA 4.0.

| Upstream (revision) | Original license | Components here | License text |
|---|---|---|---|
| HKUSTDial/Supervisor-Skills (207bc6f), © 2026 Yuyu Luo and contributors | CC BY-NC-SA 4.0 | paper-writer, paper-polish, idea-evaluator, paper-outline (`modules/tech-paper-template`, `modules/benchmark-paper-template`), research-review (`modules/pre-submission-reviewer`), paper-figure (`modules/figure-designer`, `modules/drawio-reconstruction`), rebuttal-response (`modules/rebuttal-guidance`), research-lit (`modules/deep-research`), paper-writer (`modules/intro-drafter`) | `licenses/LICENSE-supervisor-skills`; `paper-figure/modules/drawio-reconstruction/LICENSE` (MIT, © 2026 VCG-Bench Authors) |
| wanshuiyin/Auto-claude-code-research-in-sleep (ARIS; 341f914, c4535ea), © 2026 wanshuiyin | MIT | research-review, paper-claim-audit, research-lit, novelty-check, experiment-plan, experiment-bridge (`references/run-execution.md`), analyze-results, part of shared-references, `.agents/aris/tools`, `.agents/mcp-servers/codex-exec` | `licenses/LICENSE-aris`; per-skill `LICENSE` |
| Yuan1z0825/nature-skills (2375e0a) | Apache-2.0 | paper-figure, research-lit (`modules/paper-reader`), citation-and-venue (`modules/ref-verifier`), rebuttal-response, `shared-references/nature-shared`. The figures4papers assets have their own notice below. | `licenses/LICENSE-nature-skills` |
| [Chen Liu, figures4papers](https://github.com/ChenLiu-1996/figures4papers) | Upstream CC BY-NC 4.0. See the asset notice for earlier versions. | Reference scripts and previews retained in `paper-figure/assets/figures4papers` | [Upstream license](https://github.com/ChenLiu-1996/figures4papers/blob/3c181f85e82c6f24948fcaaf3be6696102b41d8d/LICENSE) and [asset notice](.claude/skills/paper-figure/assets/figures4papers/THIRD_PARTY_NOTICES.md) |
| andrehuang/research-companion (733e9e8), © 2026 Andre Huang | MIT | research-companion, brainstormer, idea-critic, research-strategist agents | `licenses/LICENSE-research-companion` |
| Orchestra-Research/AI-Research-SKILLs (773a529), © 2025 Claude AI Research Skills Contributors | MIT | `research-companion/principles/ideation-lenses.md` | `licenses/LICENSE-ai-research-skills` |
| ShaishavMaisuria/research-paper-lifecycle-skills (f9a0ed8), © 2026 Shaishav Maisuria | Apache-2.0 | `citation-and-venue/modules/select-venue` | `.claude/skills/citation-and-venue/modules/select-venue/LICENSE`, `.claude/skills/citation-and-venue/modules/select-venue/NOTICE` |
| Rimagination/good-story (978c44d), © 2026 Rimagination | MIT | `paper-outline/modules/good-story` | `.claude/skills/paper-outline/modules/good-story/LICENSE` |
| EternalWavee/benchmark-research-skill (b620e27), © 2026 Hengtao Wu | MIT | `research-lit/modules/benchmark-research` | `.claude/skills/research-lit/modules/benchmark-research/LICENSE` |
| UKGovernmentBEIS/inspect_evals (cef701f), © 2024 UK AI Security Institute | MIT | `research-lit/modules/benchmark-research/references/selection-and-validity.md` | `.claude/skills/research-lit/modules/benchmark-research/LICENSE-inspect-evals` |
| aipoch/medical-research-skills (686e09d), © 2026 AIpoch | MIT | `paper-writer/modules/limitation-and-risk` | `.claude/skills/paper-writer/modules/limitation-and-risk/LICENSE` |
| Airjiannan05/research-paper-workflow-skill (f47d131) | MIT | `experiment-bridge/references/experiment-records.md` | `.claude/skills/experiment-bridge/references/LICENSE-rpw` |
| panbibliotekar/gaidet-declaration (9fac8c0) | MIT | `paper-writer/modules/ai-use-drafter` terms | `.claude/skills/paper-writer/modules/ai-use-drafter/references/LICENSE-gaidet` |
| blader/humanizer (225a6f3), © 2025 Siqi Chen; AIScientists-Dev/academic-humanizer (v0.3.3), © 2026 AIScientists-Dev | MIT | prose checks in paper-polish and paper-writer | `references/LICENSE-humanizer`, `references/LICENSE-academic-humanizer` in both skills |
| wanshuiyin/Anti-Autoresearch (45135aa), © 2026 Anti-Autoresearch contributors | MIT | `paper-claim-audit/scripts/integrity/` (check scripts) and `paper-claim-audit/tests/integrity_fixtures/` | `.claude/skills/paper-claim-audit/scripts/integrity/LICENSE-anti-autoresearch` |

Not bundled: Python/Node dependencies (installed from their registries under
their own licenses, e.g. the MCP SDK), model weights, and
journal or conference templates other than those listed above. Check the license
of any image model you configure.
