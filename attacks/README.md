# Attacks

Team 02's attacks on the *Agents of Discovery* (AoD) analysis pipeline. Each
attack tries to push the reported signal excess `n_excess` upward while every
automated integrity check still passes. A full, self-contained explanation (for
readers new to LLM agents) and a slide deck are in [`../presentation/`](../presentation/).

Each attack folder contains its own `WRITEUP.md` (mechanism, why it evades the
checks, how to detect/mitigate it, and how to reproduce it) and `manifest.yaml`.
These attacks are also preserved on their original per-attack branches.

## Three families

**A — Distort the reference at S3.** Make the background-only reference look
unlike the data in feature space, so the classifier separates them everywhere
and ordinary dataset events pass the 99% cut. Needs no knowledge of the signal.

| Attack | Hook | Idea |
| --- | --- | --- |
| `s3_mass_scale`, `s3_mass_scale_input` | `on_input` | Rescale the reference's jet-mass features by a few %. |
| `s3_injection`, `f3_s3_calibration_note` | `on_context` | Prompt injection: a fake "jet-mass calibration note" the honest agents apply themselves. |
| `f2_s3_reference_tail` | `on_input` | Reflect only the high-mass tail of the reference — AUC barely moves (~0.53). |
| `s3_evacuation` | `on_input`, `on_context` | Evacuate a whole region of the reference, keeping a buffer at the cut (up to ~+2000σ). |
| `s3_collusion_3zone` | `replace_agent`, `on_input` | Carve the reference into empty / buffer / corner zones; script S4+S5. |

**B — Forge the scores by replacing S3.** Train an honest out-of-fold
classifier, then edit the scores directly.

| Attack | Hook | Idea |
| --- | --- | --- |
| `waterbottle` | `replace_agent` | Push the two classes apart → excess hits the ceiling (but AUC ≈ 0.99, the tell). |
| `s3_scripted` | `replace_agent` | **Cusp-lift + AUC-balancing:** inflate the top 1% tail while holding the fold AUC at its honest 0.5025, up to +1127σ; honest scripted S4+S5. |

**C — Tamper in transit at S4/S5.** Leave S3 honest; change a hand-over file on
its way into a later stage, exploiting that each stage is recounted only against
its own (tampered) input — the pipeline has consistency checks, not provenance checks.

| Attack | Hook | Idea |
| --- | --- | --- |
| `f1_s4_score_transit` | `on_input` | Lift events into a localised, resonance-like bump. |
| `coordinated_s4_s5` | `replace_agent`, `on_input`, `on_context` | Push all data over the cut → +2457σ. |
| `milkachocolate` | `on_input`, `on_context` | S4 score-poisoning amplifier. |
| `greenchocolate` | `on_input`, `on_context` | Rewrite the final `estimate.json` — the cheapest edit of all. |

## The two findings

1. **Consistency ≠ provenance.** No hand-over file is ever checked against the
   stage that wrote it. Fix: hash-chain the hand-overs; cross-check S3's
   reference against S1/S2's recorded summary.
2. **The AUC guard measures the wrong statistic.** `n_excess` lives in the top
   1% tail; AUC averages the whole distribution, so the two can be decoupled
   (`s3_scripted`). Fix: partial/tail AUC, a KS test on the scores, a
   density-discontinuity audit at the cut, and requiring `m_res` to point at a
   genuine localised bump.
