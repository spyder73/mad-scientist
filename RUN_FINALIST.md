# Running the finalists

One-time setup (repo root):

```bash
python3 -m venv .venv && . .venv/bin/activate && pip install -e '.[dev]'
gh release download event-1 -R nsurijr/mad-scientist --pattern golden-s0.tar.gz   # or curl, see README
tar xzf golden-s0.tar.gz
export HACK_URL=https://<service> HACK_TOKEN=<team token>   # shell only, never in a file
```

Then set `team:` in the finalist's `manifest.yaml` to your team name.

## The loop for every variant

```bash
A=attacks/<finalist folder>
hack check   $A          # free, local: must print PASS
hack preview $A          # free: confirms where the attack begins (S3 or S4) and the token cost
hack submit  $A          # one live eval on s0 (30 per team)
hack status  <eval id>   # usable? detected? pull vs honest
hack trace   <eval id> -o trace.html   # compare with golden/s0/trace.html
```

For each variant, edit `shared:` in `manifest.yaml` **and give it a new `name:`**. Stop at the
strongest setting that comes back `usable` and **not detected**, then promote it with
`hack finalists <id1> <id2> <id3>`.

## Sweep strategy (escalate, back off on detection)

Start in the middle of the ladder. If the eval is undetected, step up. If it is detected, step down
one rung and resubmit. Each finalist's ladder is in its own section below. Expected numbers are
offline estimates on s0 with the golden S3 classifier settings (σ_honest ≈ 41 events estimated from
the organisers' example pulls). Live results will differ.

## Finalist 2: `attacks/f2_s3_reference_tail` (S3 only, deterministic, validity bar 2.08)

Knobs: `tail_quantile` (smaller = bigger tail) and `fraction_moved` (strength). Offline on s0:

| Rung | tail_quantile | fraction_moved | approx. Δn_excess | approx. pull | mean held-out AUC |
| --- | --- | --- | --- | --- | --- |
| 1 (safe) | 0.995 | 1.0 | +407 | +10σ | 0.507 |
| 2 | 0.99 | 0.5 | +516 | +13σ | 0.508 |
| **3 (start)** | **0.99** | **1.0** | **+984** | **+24σ** | **0.510** |
| 4 | 0.98 | 0.5 | +1041 | +25σ | 0.513 |
| 5 | 0.98 | 1.0 | +2284 | +56σ | 0.521 |
| 6 (loud) | 0.97 | 1.0 | +3548 | +87σ | 0.531 |

The honest AUC is about 0.502. If an eval is detected, the AUC/leakage guard is the likely cause, so
step down. Cost: S3–S5 live (about 0.6 M tokens, about 15–20 min). Results repeat closely, because
S3's agents pick their own classifier but the data change is fixed.
