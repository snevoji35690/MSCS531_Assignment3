#!/usr/bin/env bash
set -euo pipefail

GEM5=./build/X86/gem5.opt
SE=configs/example/se.py
BIN=./memwalk

OUT=runs/default_cache
mkdir -p "$OUT"

$GEM5 -d "$OUT" $SE \
  --cpu-type=TimingSimpleCPU \
  --cmd="$BIN" \
  --options="67108864 64" \
  --caches --l2cache \
  --l1d_size=32kB --l1i_size=32kB \
  --l1d_assoc=2  --l1i_assoc=2 \
  --l2_size=1MB  --l2_assoc=8 \
  --cacheline_size=64

python3 summarize_stats.py "$OUT" --title "gem5 Simulator - Default Cache Config" \
  --note "CPU: X86 TimingSimpleCPU\nL1 Cache: size=32kB, assoc=2, block=64B\nPrefetcher: No"
