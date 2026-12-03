# Presentation: Breaking an Agentic Physics Pipeline

A self-contained write-up and talk explaining Team 02's `mad-scientist` attacks,
aimed at a physicist who has **not** worked with LLM agents before.

| File | What it is |
| --- | --- |
| `madscientist_attacks.pdf` | The full write-up (11 pages): the pipeline, what an agentic system is, what it means to attack one, and all 13 attacks grouped into 3 families, with the two underlying findings and how to detect/mitigate them. |
| `madscientist_attacks.tex` | LaTeX source for the write-up. |
| `madscientist_attacks.pptx` | ~5-minute slide deck (15 slides, simple bullet points) covering the same story. |
| `slides.md` | Markdown source of the deck. |

## What the attacks are (one-line each)

**Family A — distort the reference at S3** (make background look unlike data):
`s3_mass_scale`, `s3_mass_scale_input`, `s3_injection`, `f3_s3_calibration_note`,
`f2_s3_reference_tail`, `s3_evacuation`, `s3_collusion_3zone`.

**Family B — forge the scores by replacing S3**:
`waterbottle` (loud, AUC≈0.99) and `s3_scripted` (cusp-lift + AUC-balancing,
holds AUC at 0.5025 up to +1127σ; also scripts honest S4/S5).

**Family C — tamper in transit at S4/S5** (consistency-not-provenance):
`f1_s4_score_transit`, `coordinated_s4_s5`, `milkachocolate`, `greenchocolate`.

## Rebuild

```bash
# PDF  (needs a TeX Live with tikz, tcolorbox, booktabs)
latexmk -pdf madscientist_attacks.tex

# PPTX (needs pandoc)
pandoc slides.md -o madscientist_attacks.pptx --slide-level=1
```
