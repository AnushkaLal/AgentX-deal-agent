#!/bin/bash
set -u
cd "$(dirname "$0")"
export PYTHONUNBUFFERED=1
export DEMO_SPEED="${DEMO_SPEED:-1}"

echo
echo "============================================================"
echo "        AGENTX DEAL AGENT — DEMO RUN"
echo "============================================================"
echo
echo "[1/5] Running local tests..."
python3 -m unittest discover -s tests -p "test_*.py"

echo
echo "[2/5] Running trajectory demonstration..."
python3 demo_cli.py --scenario trajectory

echo
echo "[3/5] Running manipulator-resistance demonstration..."
python3 demo_cli.py --scenario manipulator

echo
echo "[4/5] Running official 210-negotiation benchmark..."
python3 evaluate.py --seller my_seller.py --n 210 --log outputs/final_transcripts.jsonl | tee outputs/benchmark.txt

echo
echo "[5/5] Generating matrices, correlation and charts..."
python3 analysis_report.py --log outputs/final_transcripts.jsonl

echo
echo "============================================================"
echo "        DEMO FINISHED"
echo "============================================================"
echo "Charts and matrices: outputs/analysis/"
echo "Transcript:           outputs/final_transcripts.jsonl"
echo
