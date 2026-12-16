# Business Problems and Metrics

## BP1 — Constructor Reliability Risk
**Stakeholder:** Constructor team principal / reliability engineering manager.  
**Decision:** Which constructor operations merit further reliability investigation?  
**Population:** Grand Prix race-result entries, 2015–2026. Unit: constructor and constructor-season.  
**Fields:** `constructorId`, `year`, `positionText`, `positionNumber`; join constructor name using `constructors.id`.

- Actual starts = entries excluding DNS and DNP.
- DNF rate (%) = DNF count / actual starts × 100.
- Classified-finish rate (%) = non-null `positionNumber` / actual starts × 100.
- DSQ and NC remain separate statuses.
- Minimum volume: 100 starts overall; 20 starts per constructor-season.

**Pipeline:** group status counts → minimum-volume match → lookup constructor → project rates → sort.  
**Caveat:** DNF does not establish mechanical cause or team responsibility.

## BP2 — Dependence on the Leading Driver
**Stakeholder:** Constructor team principal / sporting director.  
**Decision:** Is season GP points contribution concentrated in one driver?  
**Population:** Grand Prix race-result entries grouped by constructor-season-driver.  
**Fields:** `year`, `constructorId`, `driverId`, `points`, `positionText`.

- Driver GP points = sum of `points`, null treated as zero for summation.
- Driver starts = entries excluding DNS and DNP.
- **Participating driver = driver with at least one actual start in that constructor-season.**
- The pipeline filters `driverStarts > 0` before counting drivers or calculating the lowest driver's points.
- Team GP points = sum of participating drivers' GP points in constructor-season.
- Leading-driver share (%) = highest participating driver's points / team points × 100.
- Points gap = leading driver's points minus lowest participating driver's points.
- Retain constructor-seasons with at least 30 team starts and two or more participating drivers.

**Pipeline:** group by season/constructor/driver → filter drivers with actual starts → sort driver contributions → group by constructor-season → volume and driver-count match → lookup constructor → project share/gap → sort.

**Caveat:** Share measures concentration, not individual driver skill or cause. Car performance, substitutions, strategy and reliability affect contributions. Sprint points are excluded.
