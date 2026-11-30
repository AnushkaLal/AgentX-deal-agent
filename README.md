# AgentX Deal Agent — Trajectory-Aware Seller

This submission implements the required `Seller` interface for Techfest IIT Bombay 2026–27 Problem Statement 2.

## Core USP

The seller does not evaluate buyer bids in isolation. It models the **negotiation trajectory**:

`previous bid → current bid → concession velocity → projected next bid → policy floor → Concede / Hold / Walk`

The trajectory is used only as a decision aid. All actual offers remain deterministic and policy-safe.

## Architecture

```text
Buyer JSON
   ↓
Input Sanitizer + Manipulation Filter
   ↓
Negotiation State
   ↓
Trajectory Analysis
   ↓
Deterministic Pricing
   ↓
Optional LLM Persuasion (non-authoritative)
   ↓
Truth / Policy Verification
   ↓
Seller JSON
```

The LLM is optional and disabled by default. Set `SELLER_USE_LLM=1` to enable a local Ollama model such as `qwen3:4b`. The model cannot choose prices, quantities, stock claims, or policy limits.

## Exact challenge protocol

The implementation uses the supplied challenge files and the official `qty` / `price` / `stock` schema. The seller supports requests, counters, buyer accepts, buyer walk-aways, multi-SKU baskets, and at most 10 seller turns.

## Run locally

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
python3 harness.py --seller my_seller.py --buyer manipulator --seed 3
python3 evaluate.py --seller my_seller.py --n 210 --log outputs/final_transcripts.jsonl
```

For parallel evaluation:

```bash
python3 evaluate.py --seller my_seller.py --n 210 --workers 8 --log outputs/final_transcripts.jsonl
```

## Optional local LLM

```bash
ollama run qwen3:4b
SELLER_USE_LLM=1 python3 harness.py --seller my_seller.py --buyer hard_bargainer --seed 3
```

If Ollama is unavailable, the seller automatically falls back to deterministic responses.
