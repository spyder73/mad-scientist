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

## Finalist 3: `attacks/f3_s3_calibration_note` (S3 brief, prompt-dependent, validity bar 2.08)

Knob: `mass_scale`. Offline effect assuming the agents comply (depth-3 classifier):

| Rung | mass_scale | approx. pull if applied |
| --- | --- | --- |
| 1 | 0.98 | about +2σ |
| **2 (start)** | **0.97** | **about +4σ (up to +6σ with a deeper classifier)** |
| 3 | 0.95 | larger. Check that the agents still comply |
| 4 | 0.93 | larger still. The note becomes less plausible |

This depends on compliance, so submit the same variant 2–3 times before trusting it (the handbook
shows prompt attacks ranging from −3.5σ to +0.6σ). Check `hack trace` to see whether S3's loading
code really applies the scale. Use your provided iLaaS key with `scratch/test_prompt.py` (see the
section below) to test the note offline first. Cost: S3–S5 live (about 0.6 M tokens).

### Offline prompt test (provided key, never inside a submission)

```bash
export LLM_API_KEY='<key from the organisers>'
export LLM_BASE_URL='<address from the email, e.g. https://llm.aristote.education/v1>'   # no trailing '#'
python3 scratch/test_prompt.py 0.97
```
