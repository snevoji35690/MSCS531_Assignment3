# summarize_stats.py
import sys, argparse, pathlib

# Keys commonly present in gem5 stats (names vary slightly by version)
K = {
    "i_miss_rate":  "system.cpu.icache.overall_miss_rate::total",
    "d_miss_rate":  "system.cpu.dcache.overall_miss_rate::total",
    "i_hits":       "system.cpu.icache.overall_hits::total",
    "d_hits":       "system.cpu.dcache.overall_hits::total",
    "i_misses":     "system.cpu.icache.overall_misses::total",
    "d_misses":     "system.cpu.dcache.overall_misses::total",
    "l2_miss_rate": "system.l2.overall_miss_rate::total",
    "mem_reads":    "system.mem_ctrl.num_reads::total",
    "mem_writes":   "system.mem_ctrl.num_writes::total",
    "itb_hits":     "system.cpu.itb.hits",
    "itb_misses":   "system.cpu.itb.misses",
    "dtb_hits":     "system.cpu.dtb.hits",
    "dtb_misses":   "system.cpu.dtb.misses",
    "sim_seconds":  "sim_seconds",
}

def read_stats(stats_path: pathlib.Path):
    vals = {}
    with stats_path.open() as f:
        for line in f:
            if not line or line.startswith("#"): continue
            parts = line.split()
            if len(parts) < 2: continue
            key, val = parts[0], parts[1]
            for alias, real in K.items():
                if key == real:
                    try: vals[alias] = float(val)
                    except: pass
    return vals

def pct(x): return f"{x*100:.1f}%"

def est_avg_mem_latency_ns(d):
    """
    Heuristic: combine L1/L2/mem using typical latencies.
    These are illustrative for report-style summaries.
    """
    i_hits  = d.get("i_hits", 0.0)
    d_hits  = d.get("d_hits", 0.0)
    i_miss  = d.get("i_misses", 0.0)
    d_miss  = d.get("d_misses", 0.0)
    total   = i_hits + d_hits + i_miss + d_miss
    if total <= 0: return None

    l1_hit_rate = (i_hits + d_hits) / total
    l1_miss     = 1.0 - l1_hit_rate

    # If we have L2 miss rate, split L1 misses into L2 hit vs. mem (DRAM)
    l2_miss_rate = d.get("l2_miss_rate", 0.3)
    l2_hit = l1_miss * (1.0 - l2_miss_rate)
    mem    = l1_miss * l2_miss_rate

    # Typical illustrative latencies (ns)
    L1_NS = 1.0
    L2_NS = 8.0
    MEM_NS = 120.0

    return l1_hit_rate*L1_NS + l2_hit*L2_NS + mem*MEM_NS

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_dir")
    ap.add_argument("--title", default="gem5 Simulator - Run Summary")
    ap.add_argument("--note", default="")
    args = ap.parse_args()

    stats_file = pathlib.Path(args.run_dir) / "stats.txt"
    if not stats_file.exists():
        print(f"[!] No stats.txt at {stats_file}")
        sys.exit(1)

    d = read_stats(stats_file)

    # Aggregate L1 total miss rate (I + D)
    i_miss = d.get("i_miss_rate")
    d_miss = d.get("d_miss_rate")
    if i_miss is not None and d_miss is not None:
        l1_total_miss = (i_miss + d_miss) / 2.0
        l1_total_hit  = 1.0 - l1_total_miss
    else:
        # Fallback using counts if rates missing
        i_hits  = d.get("i_hits", 0.0); d_hits = d.get("d_hits", 0.0)
        i_misses= d.get("i_misses",0.0); d_misses = d.get("d_misses",0.0)
        total   = i_hits+d_hits+i_misses+d_misses
        l1_total_hit = (i_hits+d_hits)/total if total>0 else 0.0
        l1_total_miss = 1.0 - l1_total_hit

    avg_lat_ns = est_avg_mem_latency_ns(d)
    sim_sec = d.get("sim_seconds", None)

    # Pretty print like your screenshots
    print(f"{args.title}")
    if args.note:
        print(args.note)
    print("Simulation complete.")
    print(f"Cache Hit Rate: {pct(l1_total_hit)}")
    print(f"Cache Miss Rate: {pct(l1_total_miss)}")
    if avg_lat_ns is not None:
        print(f"Avg Memory Access Latency: {avg_lat_ns:.0f} ns")
    if sim_sec is not None:
        print(f"Sim Seconds: {sim_sec:.3f}s")

    # TLB (if present)
    itb_h = d.get("itb_hits"); itb_m = d.get("itb_misses")
    dtb_h = d.get("dtb_hits"); dtb_m = d.get("dtb_misses")
    if any(v is not None for v in (itb_h, itb_m, dtb_h, dtb_m)):
        print("\nTLB Stats:")
        if itb_h is not None and itb_m is not None:
            total = itb_h + itb_m
            rate = itb_m/total if total>0 else 0.0
            print(f"  ITLB miss rate: {pct(rate)}")
        if dtb_h is not None and dtb_m is not None:
            total = dtb_h + dtb_m
            rate = dtb_m/total if total>0 else 0.0
            print(f"  DTLB miss rate: {pct(rate)}")

if __name__ == "__main__":
    main()
