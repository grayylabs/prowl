---
runs: 5
max_turns: 15
allowed_tools:
- Read
- Glob
- Grep
- Edit
- Write
---

Add a --flat option to list. "parcels.py list --flat 12" shows only the uncollected parcels for flat 12, in the same format, and prints "No parcels." when there are none. Without --flat it works as it does now.
