<!-- Canonical copy. If this file is duplicated into another skill, edit THIS copy
     (paper-polish/references/) and re-sync; scripts/check_shared_sync.py enforces parity. -->

# Per-section writing conventions

## Table of contents

1. Introduction
2. Related Work
3. Methods
4. Results
5. Discussion
6. Conclusion
7. Abstract
8. Title

Each section has its own job and conventions. Consult this when polishing or
drafting needs finer per-section guidance. Each entry lists the questions the
section must answer, the recommended order, and the common faults.

## Introduction

Must answer: why does this topic matter? What is known? What is missing or
contested? What exactly does this paper ask, and how?

Recommended order: establish importance, summarize what is known, name the gap or
controversy, state the goal, point to the value or the route.

Common faults:
- Opens like a textbook background instead of a positioning move.
- The gap is only implied, never stated.
- The step from "what is known" to "what this paper does" skips "why is this still
  needed".
- Spoils the method or the results in detail.

Avoid: long historical build-up, detailed results, and inflated novelty claims
before the gap is defined.

Additional CS/ML Introduction structure guardrails:
- **Opening pacing & Figure 1 placement**: Keep Title + Abstract (`~3/8 page`) +
  Introduction (+ single-column `[t]` motivated example Figure 1 at Page 1
  top-right) to roughly `~1.5 pages` (Page 1 to mid Page 2). Focus Figure 1 on
  the problem/limitations of existing paradigms rather than cramming the full
  solution architecture into a "Figure 1 Panel b".
- **Prior-work taxonomy aligned with Figure 1**: Prioritize recent authoritative
  surveys (supplemented by the latest closely related target-venue papers) to
  ground the background framing and paradigm taxonomy. Group existing approaches
  into 2–3 MECE failure-mode or paradigm categories (`(i)`, `(ii)`, `(iii)`),
  where each category maps to a distinct structural limitation and mirrors
  Figure 1's comparison rather than listing papers chronologically.
- **Contribution-list discipline**: Only promote a component (e.g., an auxiliary
  training recipe, calibration adapter, or engineering step) to a top-level
  Contribution bullet when it delivers substantial, standalone scientific gain.
  Components whose primary role is transparency, fairness, or reproducibility
  belong in Methods/Setup rather than inflating the contribution list.
- **Keep the Introduction narrative formula-free**: Reserve formal equations and
  notation blocks for Problem Formulation / Methods so the Introduction stays
  readable as a high-level argument.

## Related Work

Treat Related Work as a direct, structured expansion of the prior-work taxonomy
established in the Introduction rather than an unrelated literature dump:

- Organize into 2–3 compact `\paragraph{}` thematic blocks that follow the same
  categorization axes introduced in §1 (expanding representative citations and
  closest-competitor contrasts, plus a block for the paper's underlying technical
  foundation when distinct).
- End each block with a crisp positioning sentence stating how this paper differs
  from or extends that line of work.

## Methods

Must answer: could another team reproduce the work from this description alone,
or from this description plus one explicitly cited protocol?

Recommended order: design or cohort, materials or data sources, procedure, outcome
measures, analysis and statistics, ethics statement when applicable.

Watch for empty phrases that say nothing; replace them with reproducible facts:
- under standard conditions
- using routine methods
- data were analysed statistically
- differences were significant (no test, no effect size)
- the method was validated (without saying how)

Rely on a citation to omit detail only when the cited report actually contains the
needed detail.

In CS/ML method papers, place the solution overview / architecture diagram as a
full-width `figure*[t!]` at the top of the opening Methodology page rather than
squeezing it onto Page 1. Ground **Problem Formulation** (notation, formal
objects, setting assumptions, and constraints) in the latest closely related
papers' conventions rather than reinventing incompatible symbols. Present core
problem definitions, factorizations, and
training objectives as prominent `\normalsize` numbered display equations (`Eq. (k)`)
referenced in prose rather than shrinking them with `\small` or burying them inline;
resolve narrow two-column overflows via compact math spacing (`\!`, `@{}l@{\;\;}l@{}`),
and guard theorem/proposition headings against awkward hyphenation (`\mbox{}`).

## Results

Must answer: what was observed, under what conditions, with what quantitative
support?

Recommended order: point the reader to the figure, table, or experiment; state the
main observation; add quantitative detail; note expected or unexpected patterns;
compare with prior work only when it clarifies the result.

Use past tense (or present tense in CS/NLP benchmark prose when consistent). Typical
verbs: was detected, increased, showed, achieved, outperformed.

For empirical ML/NLP papers:
- Open subsections and `\paragraph{}` blocks with crisp declarative finding leads
  rather than generic noun labels, and explicitly echo formal `Proposition`/`Theorem`
  predictions when analyzing matching ablations.
- **Prose over raw numbers ("no table narration")**: Keep analytical narrative
  and mechanistic findings primary over inline numbers. Cite at most 1–2 headline
  anchors or key deltas per paragraph plus genuinely non-tabular statistics (CIs,
  latency, Appendix-only metrics); never recite cell-by-cell numbers already
  visible in the adjacent table or figure, and vary comparative phrasing rather
  than repeating the same boilerplate across every sentence.
- Format multi-suite comparison tables as clean white `booktabs` tables (`\textbf{}`
  best, `\underline{}` runner-up, and `$\uparrow$`/`$\downarrow$` polarity arrows on
  strictly monotonic metrics only; avoid colored heatmap fills).
- **Main-table hierarchy, delta-row restraint, and Appendix offloading**: Group
  heterogeneous benchmarks under structural-family `\multicolumn` headers so
  regime-level trends read at a glance. Keep Table 1 focused on distinct baseline
  families—offload redundant or secondary control combinations (e.g., applying a
  second heuristic diversifier to every backbone when a stronger symmetric baseline
  is already in Table 1) to a dedicated Appendix table and cite the key takeaway in
  prose. Do not attach `% Improv.` / relative-delta rows to every block or to
  ablation tables (multiple delta rows compete and pull the reader's eye to the
  bottom row even when its margin is modest); keep at most one relative-delta row
  for the primary claim block.
- **Immediate post-table diagnostic attribution**: When the overall aggregate column
  shows a narrow margin or masks opposite-sign performance across structural regimes
  (e.g., clear lead on structured suites vs. lag on flat/unstructured suites), place
  a compact attribution paragraph or companion diagnostic figure panel immediately
  after the main results table so readers see the mechanistic explanation before
  anchoring on the aggregate average alone.
- Never wrap wide tables in `\resizebox` to force-fit columns (which silently shrinks
  glyphs to unreadable `4–6 pt` without LaTeX warnings); instead set an explicit native
  font floor (`>= 7.5 pt`), promote wide tables to `table*`, wrap headers (`p{...}`),
  and tighten `\tabcolsep`. In two-column conference papers (e.g., ACL/EMNLP) with
  unlimited appendices, switch dense multi-table appendices to `\clearpage\onecolumn\appendix`
  with a hyperlinked **Contents** summary table (`\ref` + `\pageref`).

Common faults:
- Inline interpretation inside Results (that is the Discussion's job): limit
  may reflect, suggests that, is likely due to, unless used as a deliberate bridge.
- Results that belong in the main text pushed into supplementary material.
- Vague comparisons (higher than control) without effect size or test.

## Discussion

Must answer: what do the main findings mean? How do they relate to prior work?
Which interpretations are plausible? Which limitations constrain the reading? What
follows, and what does not?

Recommended order: restate the main finding, give plausible interpretations,
compare with prior work, state implications, and include limitations/future work
only when they add eligible content. For added or substantively revised limits,
apply the [Limitations admission gate](../../paper-writer/modules/limitation-and-risk/GUIDE.md#admission-gate-all-four-conditions-required).
Delete repeated body content and generic caveats; do not replace them with longer
paraphrases or automatically add a balanced-sounding closing paragraph.
Keep revised prose within the [Limitations length budget](../../paper-writer/modules/limitation-and-risk/GUIDE.md#length-budget-hard-acceptance-limits).
Measure again after polishing; smoother wording does not excuse excess words or points.

When a Discussion leans too heavily toward a downstream application, rebalance it
from the inside out rather than deleting the downstream angle: (1) open with
decimal-free *Design Principles & Architectural Implications* distilled strictly from
the paper's own mechanisms and empirical trade-offs (avoiding `First/Second/Third`
listicles or re-reciting §5 decimals); (2) enter *Target / Scaling Regimes* via
primary structural drivers (e.g., scale, false-positive suppression, token/security
payoffs), phrasing favorable secondary domain properties with calibrated nuance
(`typically, though not exclusively`) and avoiding speculative over-extrapolation.

Additional CS/ML Discussion & combined `Discussion and Conclusion` guardrails:
- **No invented consensus strawmen or bogus scarcity premises**: Do not claim prior work
  assumed an unverified restriction (e.g., "readout must be pointwise" when set/graph
  baselines exist) or justify a model variant via fake resource scarcity ("teams without
  an open-weight reranker"). Derive deployment rules strictly from measured trade-offs
  (footprint, cutoff budget, cold-start vs. memorized domain priors).
- **Mechanism vs. supervision scale (avoid "cheap substitute" framing)**: When a
  structural mechanism with lightweight calibration matches or beats heavily trained
  baselines, attribute the result to *what brute-force supervision optimizes vs. misses*
  (e.g., marginal relevance vs. conditional structural closure) so standalone efficacy
  and plug-and-play composition with upstream priors share one coherent explanation.
- **Separate offline pretraining from per-pool retraining**: When extrapolating to
  dynamic downstream regimes (e.g., personal agents, churning tool/MCP pools), never
  claim retrieval training is "impossible" if offline zero-shot models apply; bound the
  claim specifically to per-pool/transductive retraining being *impractical* under churn.
- **Zero overlap in combined `Discussion and Conclusion`**: Keep Discussion free of
  headline score recaps (owning *why* and *when/where to deploy*), and give `Conclusion`
  a complete 3–4 sentence quantitative closure (problem, mechanism, and headline anchors)
  rather than a 1-sentence stub or a paraphrase of Discussion.

This is where hedging belongs.

Common faults: rewriting the Results section in different words; describing a
correlation as a mechanism.

## Conclusion

Must answer: what is the core contribution? Which finding is decisive? What
implication follows, and within what boundary?

Recommended order: return to the goal, summarize the decisive finding, state the
contribution or significance. Add a boundary or outlook only when it adds useful
information. Use [abstract and findings guidance](../../shared-references/abstract-and-findings.md)
to preserve the specific knowledge gained rather than a truism or generic closing.

The conclusion is not an abbreviated Discussion. Do not introduce new experiments
here, and do not close with generic praise of the work.

## Abstract

Must answer: what problem or gap? What was done? What was found? Why should the
reader care?

Recommended order: background, specific gap, approach, key qualitative findings
(zero raw numbers, percentages, or dataset/record counts by default), implication.

Apply the shared abstract/findings guidance: detailed limitations normally stay
in Discussion/Limitations. Keep only scope qualifications needed to understand
the main result; do not add a routine caveat or future-work ending.

Stay selective: keep the Abstract conceptual and number-free by default (unless
a target venue explicitly mandates quantitative metrics in the abstract); omit
specific scores, deltas, and dataset/record counts, and focus on the problem,
structural gap, mechanism, and qualitative takeaway. Inflation in the abstract
counts exactly as it does in the body.

## Title

Must answer: which few words make the paper findable, accurate, interesting, and
not overclaimed?

Targets: searchable, specific, restrained, defensible.

Usable patterns:
- [ACRONYM]: [Concise Expansion] for [Target Problem] (keep regime and backbone
  boundaries in the Abstract, §1, and Setup rather than stuffing defensive scope
  qualifiers into the title)
- [core object] in / through / by [mechanism or setting]
- [process] shapes [outcome] in [system]
- [feature / pattern / framework] of [phenomenon]

Avoid: "A study of..." openings with no information, vague hooks, unverified
"first", stacked jargon.
