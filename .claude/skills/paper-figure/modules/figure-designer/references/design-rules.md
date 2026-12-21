# Universal figure design rules

## Table of contents

1. Format rules
2. Typography rules
3. Colour rules
4. Caption rules
5. Axis rules
6. Decoration rules

## 1. Format rules

- **Vector format only**. Export figures as PDF, EPS, or SVG.
  Never insert PNG or JPG into a LaTeX paper; they pixelate when
  the reader zooms in. Raster is the "amateur" tell reviewers
  notice first.
- **PDF is the default**. It travels well across LaTeX distros and
  journals.
- **Avoid embedded bitmap inside vector**. A PDF generated from
  matplotlib with `format='pdf'` is preferable to a PDF that
  wraps a screenshot.
- **Compatibility**. If the target conference requires EPS, export
  in EPS directly; do not convert PDF to EPS via intermediate
  raster.

## 2. Typography rules

- **Font size at least 8pt post-scaling**. The figure will be
  scaled down when inserted into a two-column paper; design with
  the final inserted size in mind.
- **Canvas small, fonts proportional**. In Matplotlib, set the
  figure to approximately 150 by 100 points rather than a large
  canvas with small fonts. Big canvases with tiny fonts are a
  common mistake.
- **Match paper font family**. If the paper uses Times-like serif
  text, avoid sans-serif figure labels.
- **Bold sparingly**. Bold the series or data point the figure is
  arguing for; do not bold every label.
- **Unambiguous data annotations**. Floating numbers or callouts above
  grouped bars or multi-series plots must visually anchor to their exact
  target series (via direct bar-top placement, matching colour/leader line,
  or explicit label); never float an unattributed summary value over a
  multi-bar group where readers could misread which series it represents.
- **Zero edge clipping ("no tight borders")**. Visually inspect every
  rendered figure (PDF/PNG) to confirm that text labels, legends, value
  annotations, and inner boxes maintain clean breathing room from axis
  spines, panel dividers, and canvas edges.

## 3. Colour rules

- **Colour-blind safe**. Roughly 8 percent of men and 0.5 percent
  of women have colour-vision deficiencies. Use palettes designed
  for colour-blind readers (e.g., Okabe-Ito or ColorBrewer
  qualitative palettes) as the default for quantitative plots.
- **Dual encoding**. Do not rely on colour alone to distinguish
  series or states. Colour plus line style, marker shape, icons
  (`✓` / `⚠` / `✗`), or explicit text labels ensures the figure
  remains 100% legible in black-and-white print and for
  colour-vision-deficient readers.
- **Quantitative vs. schematic colour freedom**. On quantitative
  charts (bars, lines, scatter), stick strictly to colour-blind-safe
  palettes because colour carries primary series identity. On
  architecture/schematic diagrams that already carry full dual
  encoding (text labels, step numbers, icons, solid vs. dashed
  strokes), aesthetic harmony and clear luminance contrast take
  priority over rigid hue sets — muted academic/Morandi tones are
  preferred as long as grayscale readability holds.
- **Limit palette size**. Above six distinct colours, humans lose
  track. If the figure compares seven methods, group into two
  tiers (Ours in a highlight colour, others in neutral grey).
- **Contrast for the key item**. If Ours dominates, use a bold
  contrasting colour against grey baselines. If Ours does not
  dominate, do not artificially highlight it.

### Schematic & Architecture Diagram Colouring (Figure 1 / Method Overview)

When styling multi-panel motivated examples or architecture diagrams
(Draw.io, SVG, D2, Figma, PowerPoint) for top venues (ACL, NeurIPS,
ICLR, ICML, Nature):

- **Pastel fills + dark text, no heavy dark banners**. Fill
  containers and module headers with light, low-saturation tints
  (typically 85–95% white mix) paired with `0.9–1.4 pt` matching
  borders and dark slate text (`#0F172A` / `#1E293B`). Avoid
  stacking multiple full-width dark/saturated header bars that make
  a figure look like a web dashboard or slide deck.
- **Minimalist panel headers aligned with experimental plots**.
  Use clean bold panel labels (`a`, `b`) on white/light-grey
  backgrounds with a thin divider rule rather than heavy dark
  rounded title banners, matching the typography of the paper's
  quantitative figures.
- **Figure–ground separation (Existing vs. Ours)**. In side-by-side
  comparison figures, recede baseline/existing cards into neutral
  white boxes on a soft grey frame (`#F8FAFC` / `#CBD5E1`), using
  only thin-bordered pastel header strips (keyed to the paper's
  quantitative plot palette) and quiet neutral chips for normal
  hits so dashed soft-red failure chips (`✗`) stand out immediately.
  Reserve the stronger method colours for the proposed-method panel,
  and use at most **one** dark-fill focal anchor (e.g., final
  output or hero summary block) across the entire figure.
- **Strict semantic non-collision**. Never assign the same hue to a
  baseline in Panel a and a core module of Ours in Panel b. Reserve
  error-red exclusively for failures/defects — never use red for a
  beneficial pruning, gating, or short-circuit branch (use neutral
  dashed slate + a subtle positive accent for efficiency gains).
- **Cross-figure visual vocabulary**. Derive Figure 1's method and
  baseline accent hues directly from the manuscript's quantitative
  plot palette (e.g., Okabe-Ito or NMI pastel) as light-tint
  variants so Figure 1 and later result figures read as one unified
  paper.
- **Pure hex colours in vector sources**. In Draw.io/SVG files,
  write explicit hex colours (`#RRGGBB`); strip browser-emitted
  `light-dark(...)` CSS functions before PDF/LaTeX export.

## 4. Caption rules

- **Self-contained**. A reader looking only at the figure and its
  caption should understand what the figure shows and what it
  claims.
- **First sentence states the finding**, not just the setup.
  Example to avoid: "Figure 5: Results on BIRD." Example to use:
  "Figure 5: Our method consistently outperforms all baselines on
  BIRD across model sizes, with the largest gains on complex
  multi-table queries."
- **Define abbreviations** used inside the figure, in the caption
  or in a figure legend.
- **Reasonable length**. Two to five sentences. Extremely long
  captions indicate the figure is trying to do too much.

## 5. Axis rules

- **Label all axes**. Axis name and unit.
- **Honest Y axis minimum**. Do not start at zero if differences
  are in the top quintile; do not start just below the lowest
  value if differences are small.
- **Log scales labelled**. If a log scale is used, mark it.
- **Ticks at meaningful intervals**. Do not use Matplotlib default
  ticks if they produce cluttered or uninformative intervals.
- **Error bars when possible**. If the experiment was run multiple
  times, show the variance. Error bars build trust.

## 6. Decoration rules

- **No 3D**. Never use 3D bar charts, 3D pie charts, or 3D scatter
  unless the data is genuinely three-dimensional.
- **No drop shadows** on bars or points.
- **No gradient fills** unless the gradient encodes a continuous
  variable.
- **Minimal grid**. Subtle grey grid lines, not dark heavy lines.
- **No cross-hatching** for decoration; use it only if colour
  alternatives are inadequate.
- **No chart title when the caption serves the same role**. In
  academic figures, the caption is the title.

Every violation adds noise and reduces credibility. Reviewers may
not articulate the reason for their discomfort, but chartjunk
signals amateurism.

## 7. Revision discipline

- **Verify before editing on visual critiques**. When the user questions
  whether a label, layout, or visual encoding is ambiguous or incorrect,
  first verify the claim against the underlying data and rendered image,
  confirm whether it is actually an issue, and propose the replacement
  design (or 1–2 concise options) before modifying the figure script.
