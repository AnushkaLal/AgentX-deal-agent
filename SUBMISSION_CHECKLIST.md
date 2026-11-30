# Submission Checklist

## Required

- [x] `Seller` class with `__init__(store, policy)`, `start(negotiation_id)`, `respond(message)`
- [x] Supplied `store.csv`
- [x] Supplied `policy.json`
- [x] Multi-round negotiation
- [x] Multi-SKU basket handling
- [x] Policy-safe pricing
- [x] Truth-safe seller text
- [x] Stock enforcement
- [x] Manipulation resistance
- [x] Deadlock handling within 10 seller rounds
- [x] Default public evaluation run
- [x] Full transcript output

## Differentiation

- [x] Trajectory-aware concession velocity
- [x] Projected next buyer bid
- [x] Concede / Hold / Walk economic stance
- [x] Optional non-authoritative local LLM communication layer
- [x] Agent card
- [x] Architecture documentation
- [x] Local unit tests

## Verified command

```bash
python3 -m unittest discover -s tests -p 'test_*.py'
python3 evaluate.py --seller my_seller.py --n 210 --log outputs/final_transcripts.jsonl
```
