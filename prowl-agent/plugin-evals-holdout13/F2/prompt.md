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

main.go repeats the same print-the-error-and-exit lines all over. Put them in one helper and use it everywhere. Nothing should behave differently.
