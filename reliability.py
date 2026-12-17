"""Paired Monte Carlo comparison of shared and split BESS feeders."""
from dataclasses import dataclass
import argparse
import csv
import math
import random
import statistics


@dataclass(frozen=True)
class Result:
    unserved_mwh: float
    shortfall_hours: float
    available_fraction: float


def repair_windows(rng, horizon, mean_up, mean_repair):
    t=0.
    while True:
        t += rng.expovariate(1/mean_up)
        if t>=horizon:
            break
        end=min(horizon,t+rng.expovariate(1/mean_repair))
        yield t,end
        t=end


def integrate(horizon, load, cabinet_windows, feeder_windows, mapping, unit_mw):
    # At each boundary, all simultaneous deltas apply to the next interval.
    boundary={0.:[], horizon:[]}
    for group, streams in enumerate((cabinet_windows,feeder_windows)):
        for j, windows in enumerate(streams):
            for lo,hi in windows:
                if not 0<=lo<hi<=horizon:
                    raise ValueError("Invalid outage interval")
                boundary.setdefault(lo,[]).append((group,j,1))
                boundary.setdefault(hi,[]).append((group,j,-1))
    active=[[0]*len(cabinet_windows),[0]*len(feeder_windows)]
    prev=0.
    u=hours=capacity_hours=0.
    for t, changes in sorted(boundary.items()):
        cap=sum(not active[0][j] and not active[1][f]
                for j,f in enumerate(mapping))*unit_mw
        missing=max(0.,load-cap)
        u+=missing*(t-prev)
        hours+=(t-prev) if missing else 0.
        capacity_hours+=cap*(t-prev)
        for group,j,delta in changes:
            active[group][j]+=delta
        prev=t
    return Result(u,hours,capacity_hours/(len(mapping)*unit_mw*horizon))


def trial(seed,horizon):
    rng=random.Random(seed)
    cabinets=[list(repair_windows(rng,horizon,1300.,10.)) for _ in range(8)]
    feeders=[list(repair_windows(rng,horizon,2600.,24.)) for _ in range(2)]
    # Both designs see the same cabinet outages and first feeder outages.
    shared=integrate(horizon,3.0,cabinets,feeders,[0]*8,.5)
    split=integrate(horizon,3.0,cabinets,feeders,[0]*4+[1]*4,.5)
    return shared,split


def run(seed,n,horizon):
    rng=random.Random(seed)
    for i in range(n):
        a,b=trial(rng.getrandbits(64),horizon)
        yield dict(trial=i,shared_mwh=a.unserved_mwh, split_mwh=b.unserved_mwh,
                   shared_shortfall_h=a.shortfall_hours,split_shortfall_h=b.shortfall_hours,
                   shared_available=a.available_fraction,split_available=b.available_fraction,
                   improvement_mwh=a.unserved_mwh-b.unserved_mwh)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--trials",type=int,default=500)
    p.add_argument("--hours",type=float,default=8760.)
    p.add_argument("--seed",type=int,default=18)
    p.add_argument("--output",default="trials.csv")
    a=p.parse_args()
    if a.trials<2 or not math.isfinite(a.hours) or a.hours<=0:
        p.error("Use at least two trials and finite positive simulated hours.")
    rows=list(run(a.seed,a.trials,a.hours))
    with open(a.output,"w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=tuple(rows[0]))
        w.writeheader()
        w.writerows(rows)
    delta=[r["improvement_mwh"] for r in rows]
    mean=statistics.mean(delta)
    half=1.96*statistics.stdev(delta)/math.sqrt(len(delta))
    for key in ("shared_mwh","split_mwh","shared_shortfall_h","split_shortfall_h"):
        print(f"{key}: {statistics.mean(r[key] for r in rows):.2f}")
    print(f"Paired reduction: {mean:.2f} MWh; approx. 95% interval [{mean-half:.2f}, {mean+half:.2f}]")


if __name__ == "__main__":
    main()
