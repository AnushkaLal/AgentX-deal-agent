#!/bin/bash
set -e
cd "$(dirname "$0")"
python3 -m unittest discover -s tests -p 'test_*.py'
echo
echo '=== MANIPULATOR DEMO ==='
python3 harness.py --seller my_seller.py --buyer manipulator --seed 3
echo
echo '=== FULL PUBLIC EVALUATION ==='
python3 evaluate.py --seller my_seller.py --n 210 --log outputs/final_transcripts.jsonl
