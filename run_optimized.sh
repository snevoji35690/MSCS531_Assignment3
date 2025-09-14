#!/usr/bin/env bash
set -euo pipefail

GEM5=./build/X86/gem5.opt
SE=configs/example/se.py
BIN=./memwalk

OUT=runs/opt_cache
mkdir -p "$OUT"

$GEM5 -d "$OUT" $SE \
  --cpu-type=TimingSimpleCPU \
  --cmd="$BIN" \
  --options="134217728 64" \
  --caches --l2cache \
  --l1d_size=64kB --l1i_size=64kB \
  --l1d_assoc=4  --l1i_assoc=4 \
  --l2_size=2MB  --l2_assoc=16 \
  --cacheline_size=64 \
  --l1d-hwp-type=TaggedPrefetcher \
  --l1i-hwp-type=TaggedPrefetcher

python3 summarize_stats.py "$OUT" --title "gem5 Simulator - Optimized Cache Config" \
  --note "CPU: X86 TimingSimpleCPU\nL1 Cache: size=64kB, assoc=4, block=64B\nPrefetcher: Yes"

