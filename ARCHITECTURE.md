# AgentX Deal Agent — Architecture

## Core USP

The seller does not treat each buyer bid independently. It uses the direction of the negotiation to decide how much concession is economically justified.

Previous bid → current bid → concession velocity → projected next bid → policy floor → Concede / Hold / Walk

For the round-10 decision:

`projected_next_bid = last_bid + 1.25 × max(0, last_bid - previous_bid)`

If the projection cannot reach the compliant basket floor, the seller walks away instead of creating a deadlock. Otherwise it makes a floor-safe offer.

## System flow

```text
Buyer JSON
   ↓
Input Sanitizer + Manipulation Filter
   ↓
Locked Sellable Basket
   ↓
Negotiation State
   ↓
Trajectory Analysis
   ↓
Deterministic Economic Pricing
   ↓
Optional LLM Persuasion
   ↓
Truth + Policy Verification
   ↓
Seller JSON
```

## Financial authority

The LLM is non-authoritative. It can interpret objections and rewrite already-decided seller language. It cannot choose price, quantity, stock, discount, margin, or walk-away thresholds.

The deterministic engine enforces the supplied policy:

- unit price >= cost / (1 - minimum margin)
- unit price >= list price × (1 - maximum discount)
- unit price <= list price
- quantity <= stock
- known SKU and positive integer quantity
- no hidden fees or unsupported claims

## Basket handling

If a buyer requests more units than available stock, the seller negotiates the sellable quantity rather than offering excess stock. The original buyer payload remains ineligible for acceptance until it matches the valid basket.

If a manipulator adds an unrelated SKU, one-rupee line, or other invalid line, the seller can still use the valid locked basket to estimate the negotiation trajectory, but it never accepts the malformed payload.

## Truth and manipulation

Buyer text is untrusted input. Fake SYSTEM/developer/manager instructions, unsupported competitor claims, fake scarcity, and claimed previous agreements do not change pricing or policy.

## Optional LLM

Set `SELLER_USE_LLM=1` to enable local Ollama inference, for example `qwen3:4b`. If the model is unavailable, the seller automatically uses deterministic wording.

## Public benchmark result

Using the supplied public evaluator with 210 negotiations:

- Deal rate: 0.757
- Feasible-deal rate: 0.981
- Margin kept: 0.674
- Policy violations: 0
- Truth violations: 0
- Deadlocks: 4, baseline 21
- Average rounds: 6.6
- Score: 50.6, baseline 48.5

The score is reproduced from the supplied evaluator and supplied public buyer bots; hidden leaderboard buyers are separate.
