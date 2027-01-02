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

cancel 99 says "Cancelled #99." but there is no booking 99. It should say there's no such booking instead of pretending.
