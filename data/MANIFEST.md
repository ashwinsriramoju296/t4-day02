# Data manifest: t4-day02

No dataset slice is committed in this repo.

WELLTRIAGE, BERTHCLOCK and ATELIERFLOW use no dataset. They are deterministic rule services. Their test inputs are synthetic fixtures in `tests/fixtures/`, each marked `"synthetic": true` in the file. The modules reject any record that is not marked synthetic. The CLI writes decisions to a JSON store (`data/decisions.json`) created at run time; that file is an output, not committed data.
