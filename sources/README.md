# Dataset Source (`plos-0238000-motor.csv`)

This directory excludes the 47.6 MB raw CSV (`sources/plos-0238000-motor.csv`) from Git history.

To download and verify it locally before re-running full `capping_protocol.py` experiments or auditing Table 1 raw totals:

```bash
python -B -X utf8 experiment/fetch_plos_data.py
```

Expected verified metadata (`OBSERVED`):
- Upstream source: Su & Bai (2020), *PLOS ONE* 15(8): e0238000 (`https://doi.org/10.1371/journal.pone.0238000.s002`)
- Rows: `668,897` policies (`24,944` positive-claim policies, `643,953` zero-claim contracts)
- Total recorded policy loss (`ClaimNb * ClaimSev`): `59,909,759.83` (`4,075,400.56` max single policy = `6.80%`)
- SHA-256: `1aefa1465b667555a9341dc8eca11328a448f585dbebc3a2c4dfab0f9b207941`
