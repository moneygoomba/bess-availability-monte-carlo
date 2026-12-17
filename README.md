# BESS Availability Monte Carlo

Compare two fictional collector layouts that serve the same 3 MW dispatch obligation from eight 0.5 MW cabinets. One layout has a shared feeder. The other splits the cabinets evenly across two feeders. A failed shared component removes all cabinets attached to it, even when the cabinets themselves are healthy.

~~~sh
python reliability.py --trials 500 --seed 18
python -m unittest -v
~~~

The simulation draws up and repair intervals from exponential distributions and integrates shortfall at exact outage boundaries. It pairs designs on the same simulated cabinet failures and first-feeder failures, then reports energy shortfall, shortfall hours, and an approximate sampling interval for the mean difference. The [sample trials](sample-trials.csv) are generated from the CLI.

Each simulated year starts fully available. Outage rates are illustrative, not field estimates. The confidence interval covers Monte Carlo sampling error only; it does not cover the uncertainty in failure rates or dispatch obligations. The split design cannot reroute power. The model holds requested load constant and does not model stored energy, grid disturbances shared across both feeders, repair crews, or planned outages.

## What the demo shows

In 500 paired runs, splitting the feeder cut average unserved energy from 243.92 to 162.36 MWh per simulated year. Shortfall hours rose from 81.45 to 158.94 because either feeder can cause a partial shortfall, even though a single outage no longer removes all capacity. Those are different reliability metrics and can legitimately move in opposite directions.
