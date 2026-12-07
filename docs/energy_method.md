# Energy measurement method

## Purpose
Calibrate how much extra energy an LLM needs per input token and per
generated token, so that token counts from the daily Observatory runs can be
turned into a relative energy index. This is a calibration of a *method* on a
small open model, not a measurement of any API model.

## What was measured
- Model: `gemma3:1b` (a small open-weight model, quantized build as shipped
  by Ollama), run locally with Ollama on CPU.
- Machine: a Windows laptop with 16 GB RAM and no dedicated GPU, on battery.
- Quantity: whole-laptop power draw above its idle level.

## Instrument and its limits
- Power source: the battery's `DischargeRate` reading
  (Windows WMI `BatteryStatus`), sampled about every 0.5 s.
- The reading is noisy and lags real power: after a load stops, the value can
  stay frozen at its last busy level for about 50 seconds. All analysis
  therefore integrates over the workload plus a 70 s lag window.
- The battery meter was not calibrated against an external wall meter.

## Conditions (verify these against what you did)
- Charger unplugged; battery above 60% at the start.
- Screen timeout and sleep disabled on battery; fixed brightness.
- No other applications running.
- Each trial: 150 s settling, 120 s idle, 480 s workload, 120 s idle.
- Requests sent to 127.0.0.1 (using `localhost` added about 3 s per request
  through a name-resolution delay and was removed from the method).

## Workloads (each repeated in 2 sessions)
1. short prompt, very short answer (about 650 calls per trial)
2. long prompt (about 650 tokens), one-word answer
3. short prompt, long answer (fixed at 300 tokens)
Every prompt begins with a random number, to prevent prompt reuse.

## Analysis
- Baseline: mean idle power before the workload (first 20 s excluded) and
  after it (first 70 s excluded).
- Extra energy: power above that baseline, integrated over the workload and
  the lag window.
- Fit: extra energy = a x (input tokens / 1000) + b x (generated tokens / 1000),
  least squares over the three trials. Ranges come from using the higher or the
  lower of the two idle baselines.

## Results
| Session | a, Wh per 1,000 input tokens | b, Wh per 1,000 generated tokens | b / a |
|---|---|---|---|
| 1 | 0.0379 (0.0366 to 0.0393) | 0.1475 (0.1439 to 0.1510) | 3.9 |
| 2 | 0.0363 (0.0349 to 0.0377) | 0.1303 (0.1120 to 0.1485) | 3.6 |

Stated assumption used in the project: input 0.035 to 0.039, generated
0.110 to 0.150 Wh per 1,000 tokens. Each trial matches its fit within 6%.

## Limits
- One small model, one laptop, one processor type, two sessions.
- Includes the machine's other consumers (memory, fans), net of the idle baseline.
- Baseline drift between idle phases of up to about 3.5 W was seen in
  some trials and drives most of the stated range.
- Generation was about 3.5 to 4 times as costly as reading a token. A larger
  model on a data-center accelerator will have different costs.

## How the project uses it
`observatory.energy_assumptions` stores the ranges and `observatory.energy_index`
applies them to daily token counts. The resulting "index Wh" assumes the same
energy per token for every model, so it compares *token work*, not real energy.
It must not be quoted as the energy of any API model, and it is not comparable
with published per-prompt figures from model providers.

## Reproduce
`measure/battery_sampler.ps1`, `measure/experiment.py`, `measure/analyze.py`.
Raw measurement files are not committed.