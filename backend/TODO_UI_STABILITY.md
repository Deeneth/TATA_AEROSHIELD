# UI Stability Work - Dashboard

- [x] Refactor `visualization/dashboard.py` to clearly separate STATIC layout vs LIVE updating fragment.
- [x] Move section headings (Telemetry History / Physics Alerts) outside `@st.fragment` so they never flicker.

- [x] Fix top metric cards: create card containers once (equal width/height) and update only values in fragment.
- [x] Keep plotly chart placeholders persistent (mount once) and reduce reflow.
- [x] Ensure CSS is injected only once per session.

- [x] Verify: during continuous auto-refresh, layout remains stable, headers never disappear, cards remain aligned.

