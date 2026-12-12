# Stage 3 – Back-test (checkpoint 2, before the first real shortlist)

Run stage 2 on last season's snapshot, then for each role:
`python -m src.backtest --rankings data/processed/<last-season>/rankings_<role>.csv --anchors <anchor names>`.

Use leave-one-out: build the profile from the other anchors when ranking each anchor,
otherwise the test is circular (an anchor always looks like a profile it is part of).
For a role with a single anchor, use that anchor's previous season as the profile.

Pass criteria:
- At least 5 of 6 anchors rank in the top 10% of their own role by fit.
- Changing any single feature weight by ±20% moves no top-10 player more than 10 places.

Report to the owner:
- Each anchor's percentile rank, pass or fail.
- The 10 players most similar to each anchor (does the list look like the role?).
- Which features drive the fit most.

If it fails, propose specific changes to features or weights, rerun, and show both results.
Do not produce a real shortlist until the owner approves the back-test.
