- [x] Step 1: Refactor dashboard rendering to minimize rerender scope (keep static layout outside the fragment).
- [x] Step 2: Ensure CSS is injected only once per session (avoid reinjection each fragment tick).
- [x] Step 3: Mount plotly charts once using placeholders, then update only their data (no figure recreation when refreshing).
- [x] Step 4: Stop caching figure creation based on changing args; cache only the static layout/template.
- [x] Step 5: Verify smooth updates: no dark flash, no chart recreation, CPU/memory stable.

