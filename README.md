# SafeRoute Nagpur — Streamlit App

## What's here
```
saferoute-streamlit/
├── streamlit_app.py    # UI — Streamlit entry point
├── logic.py             # Routing/scoring logic — NO Streamlit dependency
├── test_logic.py        # Test suite for logic.py — actually run, all passing
├── requirements.txt
├── .gitignore
└── data/
    └── area_risk_scores.json   # your uploaded model output
```

## Honesty about what was actually tested here

This sandbox has **no internet access**, so `streamlit`, `folium`, and
`streamlit-folium` could not be installed or actually run here. To avoid
guessing, the app is split in two:

- **`logic.py`** — all routing, scoring, distance, and SOS-logging logic,
  with zero Streamlit dependency. This WAS installed-free testable, and
  `test_logic.py` actually ran against your real `area_risk_scores.json`:
  **21/21 checks passed**, including every possible area-pair route,
  adjacency graph symmetry, and a route-scoring sanity check against a
  manual calculation. Run it yourself to confirm: `python test_logic.py`

- **`streamlit_app.py`** — the UI layer. This was syntax-checked
  (`py_compile` + `ast.parse`, both clean) and manually reviewed line by
  line against the Streamlit API. One real bug was caught and fixed this
  way: selecting a destination, then changing the source dropdown to match
  it, would have crashed with a `StreamlitAPIException` because of a stale
  session-state value — that's now guarded against. But this file was
  **not executed** end-to-end with a live Streamlit server, since the
  package isn't installable here. **Please run it locally once before
  deploying** (command below) — if anything errors, send me the traceback
  and I'll fix it immediately.

## Run it locally first (recommended before deploying)
```bash
cd saferoute-streamlit
pip install -r requirements.txt
python test_logic.py        # should print "ALL CHECKS PASSED"
streamlit run streamlit_app.py
```
Opens at `http://localhost:8501`.

## Push to your existing GitHub repo

I don't have access to your GitHub account, so these commands are for you
to run. If you're adding this to the `saferoute-nagpur` repo from before,
put these files in a new folder (e.g. `streamlit/`) or a separate repo —
your call. From inside this project folder:

```bash
git init
git add .
git commit -m "Add Streamlit version of SafeRoute Nagpur"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```
If `remote add origin` fails because it's already set (e.g. you're adding
this into the existing Flask repo), use `git remote set-url origin ...`
instead, or just `git push` if it's already configured.

## Deploy on Streamlit Community Cloud (free)
1. Go to [share.streamlit.io](https://share.streamlit.io) → sign in with GitHub
2. **New app** → pick your repo and branch
3. **Main file path:** `streamlit_app.py` (or `streamlit/streamlit_app.py`
   if you nested it in a subfolder)
4. Click **Deploy**

Streamlit Cloud installs everything from `requirements.txt` automatically —
no separate build/start command needed (unlike the Flask+Render setup from
before).

## Known limitations, stated plainly
- **SOS location**: pure Streamlit has no browser geolocation API, so the
  SOS button uses your selected "From" area as a location stand-in rather
  than real GPS coordinates. A true live-location SOS would need a small
  custom Streamlit component or a JS bridge — outside plain Streamlit's
  built-in capabilities.
- **SOS log persistence**: `data/sos_log.json` is written to local disk.
  Streamlit Cloud's filesystem is ephemeral — it resets on redeploy/restart,
  so don't treat this as durable storage for a real deployment.
- **Routing model**: routes are area-to-area hops over a fixed adjacency
  graph (same approach as your original app.js), not real street-level
  routing — this mirrors what you had before, not a regression.
