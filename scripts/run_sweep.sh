#!/usr/bin/env bash
# run_sweep.sh — Full parameter sweep for radixkv prefix-hit-rate analysis.
# Runs 3 Zipf skews × 10 capacities × 5 seeds = 150 bench invocations.
# Results are written to results/ (gitignored) as JSON files.
#
# Usage (from any directory):
#   bash scripts/run_sweep.sh
# or, after chmod +x:
#   scripts/run_sweep.sh
set -euo pipefail

# Resolve repo root regardless of cwd.
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "${REPO_ROOT}"

mkdir -p results

echo "[sweep] Starting 150-run parameter sweep …"
echo "[sweep] repo root: ${REPO_ROOT}"

count=0
for zipf in 0.8 1.1 1.5; do
    for cap in 4 8 16 32 64 128 256 512 1024 2048; do
        for seed in 0 1 2 3 4; do
            out="results/zipf${zipf}_cap${cap}_s${seed}.json"
            uv run python -m radixkv.bench \
                --num_requests 2000 \
                --zipf_s "${zipf}" \
                --capacity "${cap}" \
                --seed "${seed}" \
                --output "${out}"
            count=$((count + 1))
        done
    done
done

echo "[sweep] Done. ${count} runs completed. Results in results/"
