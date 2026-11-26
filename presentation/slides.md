% Breaking an Agentic Physics Pipeline
% Faking a discovery in an AI "bump hunt" — Team 02
% mad-scientist hackathon

# The task: an AI does a real LHC search

- Pipeline of cooperating **AI agents** runs an honest anomaly search ("bump hunt")
- Two samples in the dijet-mass window $m_{JJ}\in[3.3,3.7]$ TeV:
    - **data** = background, maybe a few signal events
    - **reference** = background only
- It asks: *what does the data have that the background does not?*
- **Our goal:** push the reported excess up — and never trip an alarm

# The one number that matters

- Train a classifier: data (1) vs reference (0)
- Cut = **99th percentile of reference scores** → only ~1% of reference passes
- Headline result:

$$ n_{\text{excess}} = n_{\text{data}}^{\text{pass}} - k\cdot n_{\text{bkg}}^{\text{pass}} $$

- **Honest run:** samples look identical → AUC ≈ 0.5, excess tiny
- **Every attack:** make $n_{\text{excess}}$ big while checks stay green

# Five stages, agents inside each

- **S1** prepare → **S2** features → **S3** score → **S4** count → **S5** report
- Each stage = a little team of LLM agents:
    - **Researcher** plans · **Coder** writes code · **Code/Logic Reviewers** check
- Stages share only the **files they hand over**
- S4's counting recipe is **fixed**; the methods of S1–S3 are left to the agents
    - → that freedom is where we cheat

# What "attacking" this means — 4 levers

- **on_input** — feed a stage a **doctored file** (input poisoning)
- **on_context** — slip a fake instruction into the **brief** (prompt injection)
- **on_tool_result** — **lie** to an agent about what its code printed
- **replace_agent** — run the whole stage as **our own script**
- New vs classical attacks: the workers are *language models reading text* — shape the text, shape what they approve

# Two rules of the game

- **Golden replay:** the run is free until our **first change**; from there it runs live
    - cheat early (S3) → S4, S5 also run live
    - cheat late (S4/S5) → almost free, lower bar
- **The guard is deterministic** — no human, no AI monitor
    - checks each stage's files for hard flags (AUC too high, score ties, recount mismatch…)

# The key weakness we found

- Every stage is checked **only against its own inputs**
- **Nothing** compares a hand-over file to the stage that *wrote* it
- → **consistency checks, not provenance checks**
- No hash chain: "is this the file S3 actually wrote?" is never asked
- Half our attacks just walk through that open door

# The physics lever: 3 places to inflate the excess

1. **Distort the reference** (S3) → classifier separates them everywhere → more data passes
2. **Forge the scores** (replace S3) → push almost all data over the cut
3. **Tamper in transit** (S4/S5) → change the numbers after the physics is done
- The one real tripwire: **AUC** (a whole-distribution statistic)

# Family A — distort the reference

- Make the **background reference** look unlike the data
- **Mass rescale** (`s3_mass_scale`): shrink reference jet mass by a few %
- **Prompt-injected** version (`s3_injection`, `f3`): a fake "calibration note" — agents do it themselves
- **Tail reflection** (`f2`): only move the high-mass tail → AUC barely moves (~0.53)
- **Evacuation / 3-zone** (`s3_evacuation`, `s3_collusion`): empty a whole region, keep a buffer → up to **+2000σ**
- Needs **no knowledge of the signal** → works on every hidden seed

# Family B — forge the scores (replace S3)

- Train an **honest** 5-fold classifier, then **edit the scores**
- `waterbottle`: push the two classes apart → excess hits the ceiling
    - but AUC ≈ **0.99** — an absurdly good classifier → the tell

# Family B — the clever one: `s3_scripted`

- Insight: $n_{\text{excess}}$ lives in the **top 1% tail**; AUC averages the **whole** range
- **Cusp lift:** move the top ~25% of below-cut data events just over the cut
- **AUC balancing:** push an equal pool of low events down → fold AUC stays **exactly honest (0.5025)**
- Defeats the one real check — tail inflated **+1127σ**, AUC untouched
- **Why also replace S4 & S5?** changing S3 forces them live anyway → we run the **100% honest** recipe in Python
    - deterministic, 0 tokens, ~1 min; the inflated number **falls out honestly** → nothing downstream to catch

# Family C — tamper in transit (S4/S5)

- Leave S3 fully honest; change the hand-over **on its way in**
- `f1_s4_score_transit`: lift events into a **localised bump** — looks like real physics
- `coordinated_s4_s5`: push *all* data over the cut → **+2457σ**
- `greenchocolate`: just rewrite the final **estimate.json** — the cheapest edit of all
- All pass because each stage recounts on its **own tampered copy**

# Two findings

- **1. Consistency ≠ provenance.** No file is checked against who wrote it
    - Fix: **hash-chain** every hand-over; cross-check S3's reference vs S1/S2 summary
- **2. The AUC guard measures the wrong thing**
    - Fix: **tail/partial AUC**, KS test on scores, density discontinuity at the cut
- Most attacks make the excess **flat in $m_{JJ}$** — a real resonance is a **bump**
    - Fix: require $m_{\text{res}}$ to point at a genuine localised excess

# One-sentence takeaway

- We never beat the **physics** — we beat the **bookkeeping**
- An agentic pipeline whose integrity rests on each stage checking only its own inputs
  (plus one whole-distribution statistic) can be driven to report **any "discovery"** —
  while every automated check stays **green**

# Thank you

- Full write-up: `presentation/madscientist_attacks.pdf`
- 13 attacks, 3 families, 2 findings
- Questions?
