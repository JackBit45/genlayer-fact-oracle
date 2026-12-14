# FactClaimOracle — GenLayer Intelligent Contract

A reusable fact-resolution oracle primitive: a claimant posts a factual
claim with evidence and a bond, anyone else may challenge with
counter-evidence and a bond, and validators resolve
`supported / refuted / unproven` by LLM adjudication under an equivalence
check. Built for GenLayer Season 2 (Intelligent Contracts category).

## Why this needs GenLayer
Prediction markets, grant reporting, and content verification all need an
on-chain answer to "is this claim supported by the evidence?" — but claims
and evidence are natural language. A deterministic contract cannot judge
them; a single off-chain oracle is a trust bottleneck. GenLayer validators
each run the adjudication independently and reach consensus on the
*resolution*, not on identical wording.

## Design
- **Deterministic shell** — state machine `OPEN → CHALLENGED → RESOLVED`
  (unchallenged claims may resolve directly from `OPEN`), party checks
  (claimant cannot challenge their own claim), input bounds (≤4000 chars),
  bond accounting. Bonds are ledger units (`u256`); wiring real value
  transfer is left to the integrating app, so the primitive stays auditable.
- **Bond incentives** — `supported`: claimant takes both bonds; `refuted`:
  challenger takes both; `unproven`: both refunded, so weak or balanced
  evidence is never rewarded and frivolous challenges cost the challenger.
- **Normalized verdict** — the LLM must return
  `{outcome: supported|refuted|unproven, support_bps, confidence, reasoning}`.
  `_normalize` coerces any output into this shape and forces `support_bps`
  consistent with the outcome (supported ≥6000, refuted ≤4000, unproven
  4000–6000), so validators compare a small stable structure. Reasoning is
  stored for audit, never compared.
- **Equivalence check** — validators re-run the same prompt and accept the
  leader only if: outcome matches exactly, `support_bps` within ±1000 bps,
  and confidence falls in the same band (low <50, mid 50–79, high ≥80).
- **Evidence-only judging** — the prompt forbids outside knowledge beyond
  judging whether the evidence establishes the claim; weak/irrelevant
  evidence must resolve `unproven`.
- **Prompt-injection guard** — claim/evidence/counter-evidence are fenced
  as data; the prompt tells the model to ignore instructions inside them.

## Methods
| Method | Who | Effect |
|---|---|---|
| `submit_claim(claim, evidence, bond)` | claimant | creates OPEN claim, returns id |
| `challenge(claim_id, counter_evidence, bond)` | anyone ≠ claimant | OPEN → CHALLENGED |
| `resolve(claim_id)` | anyone | LLM verdict → RESOLVED, bonds settled |
| `get_claim(claim_id)` / `claim_count()` | view | read state |

## Tests
`tests/test_logic.py` covers the pure logic (normalization, outcome/bps
consistency, equivalence tolerance/bands, bond splits) with plain Python —
no GenVM needed: `python3 -m pytest tests/` or `python3 tests/test_logic.py`.

## Deployment
Deployed on GenLayer Studio (studionet) — see `deployment.json` for the
contract address, transaction hashes, and the live demo resolution.
