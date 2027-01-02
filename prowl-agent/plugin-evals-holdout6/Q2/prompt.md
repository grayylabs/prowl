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

Let reception add a short note to a parcel. "add 12 DPD --note fragile" stores it as "note", and list and overdue show it in brackets at the end of the line. Parcels without a note print exactly as they do today.
