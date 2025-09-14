#!/usr/bin/env bash
set -euo pipefail

GEM5=./build/X86/gem5.opt
SE=configs/example/se.py
BIN=./memwalk

run_one () {
  local OUT="$1"; shift
  mkdir -p "$OUT"
  $GEM5 -d "$OUT" $SE \
    --cpu-type=TimingSimpleCPU \
    --cmd="$BIN" \
    --options="268435456 4096" \
    --caches --l2cache \
    --l1d_size=32kB --l1i_size=32kB \
    --l1d_assoc=2 --l1i_assoc=2 \
    --l2_size=1MB  --l2_assoc=8 \
    --cacheline_size=64 \
    "$@"
}

# Baseline TLB capacity (typical defaults)
run_one runs/vm_default

# Larger TLBs (if your gem5 exports these params via se.py; if not, use a small custom config)
run_one runs/vm_big_tlb --itb_size=128 --dtb_size=128 || true

python3 summarize_stats.py runs/vm_default --title "gem5 VM Run - Default TLB/Page Settings" \
  --note "VM: enabled (SE mode)\nTLB: default entries"
python3 summarize_stats.py runs/vm_big_tlb --title "gem5 VM Run - Enlarged TLBs" \
  --note "VM: enabled (SE mode)\nTLB: itb=128, dtb=128 (if supported)"
