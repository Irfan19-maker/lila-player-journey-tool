# LILA BLACK — Player Journey Visualizer

A browser-based visualization tool for LILA BLACK gameplay telemetry. Shows player paths, combat events, and heatmaps on game minimaps. Built for Level Designers, no code knowledge required.

**Live URL:** *(deploy to Vercel/Netlify — see instructions below)*  
**Data:** 5 days of production gameplay (Feb 10–14, 2026) · 1,143 player-match sessions · 738 unique matches

---

## Features

- **Player Journey Paths** — human and bot movement trails on the correct minimap
- **Event Markers** — kills, deaths, loot pickups, and storm deaths as colored pins
- **Heatmap Overlay** — traffic density rendering across all paths
- **Timeline Playback** — replay any match at 0.5×–5× speed
- **Filters** — by map, date, player type (human/bot), event type
- **Match Browser** — sorted by human player count for quick access
- **Stats Dashboard** — dataset-level analytics and 4 key level-design insights

---

## Running Locally

The tool is a **single HTML file** — no server, no dependencies, no install.

```bash
open lila_viz.html   # macOS
start lila_viz.html  # Windows
xdg-open lila_viz.html  # Linux
```

Or serve it with any static server:
```bash
python3 -m http.server 8080
# then open http://localhost:8080/lila_viz.html
```

---

## Deploying (share a URL)

**Netlify Drop** (fastest):
1. Go to [netlify.com/drop](https://app.netlify.com/drop)
2. Drag `lila_viz.html` onto the page
3. Done — you get a public URL in 30 seconds

**Vercel:**
```bash
npx vercel --yes
```

**GitHub Pages:**
1. Push `lila_viz.html` to a GitHub repo
2. Rename it to `index.html`
3. Settings → Pages → Deploy from main branch

---

## Re-generating from New Data

When new Parquet files are available, regenerate with:

```bash
# Install dependency
pip install pyarrow pillow

# Run extraction
python3 extract.py player_data/

# This overwrites gamedata.js and rebuilds lila_viz.html
```

The `extract.py` script handles:
- Reading all `.nakama-0` parquet files
- Decoding event byte columns
- Coordinate validation and coordinate → UV mapping
- Minimap resizing to 512×512
- Injecting data into the HTML template

---

## File Structure

```
lila-viz/
├── lila_viz.html          ← The complete tool (open this)
├── extract.py             ← Python script to regenerate from new data
├── README.md              ← This file
├── ARCHITECTURE.md        ← Tech decisions, data flow, trade-offs
└── INSIGHTS.md            ← 3 level-design insights from the data
```

---

## Tech Stack

- **Frontend**: Vanilla HTML/CSS/JS · HTML5 Canvas · No frameworks
- **Data processing**: Python + pyarrow (offline extraction step)
- **Fonts**: Barlow Condensed + Share Tech Mono (Google Fonts CDN)

## Notes

- The tool works fully offline after initial load (fonts cache after first visit)
- February 14 data is partial (data collection was still in progress)
- Without `pyarrow`, the included `extract.py` uses a binary scanner fallback that extracts path coordinates but places event markers at last-known position rather than exact event coordinates
