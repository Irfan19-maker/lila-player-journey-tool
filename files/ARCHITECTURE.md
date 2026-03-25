# ARCHITECTURE.md — LILA BLACK Player Journey Visualizer

## Tech Stack & Why

| Layer | Choice | Rationale |
|-------|--------|-----------|
| Frontend | Vanilla HTML/CSS/JS (single file) | Zero dependencies, instant browser load, no build step — Level Designers can open it directly without setup. Chosen over React/Streamlit for portability. |
| Data format | Parquet → embedded JSON | Parquet is columnar and not browser-native. Converted at build time to flat JSON arrays embedded in the HTML. |
| Rendering | HTML5 Canvas 2D | GPU-accelerated for paths, perfect for overlay compositing (paths + heatmap + markers). SVG would stall at 1000+ paths. |
| Heatmap | Radial gradient compositing | Pure canvas `radialGradient` with `screen` blending on an offscreen canvas — no WebGL needed, smooth enough for this scale. |

---

## Data Flow: Parquet → Browser

```
player_data/
└── February_XX/
    └── {user_id}_{match_id}.nakama-0   (Parquet files)
          │
          ▼
    extract.py (Python, pyarrow)
          │  reads parquet, decodes events, extracts x/z coords
          │  groups by match_id, adds synthetic timestamps
          ▼
    data.json  (flat array of player-match objects)
          │
    minimaps/  → resized to 512×512 → base64 PNG/JPEG
          │
          ▼
    lila_viz.html  (inline JS vars: MATCHES + MINIMAPS)
          │
          ▼
    Browser: init() → loadImages() → buildUI() → redraw()
```

### Key Data Structure
```js
MATCHES = [
  {
    id: "match-uuid",
    map: "AmbroseValley",
    date: "February 10",
    players: [
      {
        uid: "uuid-or-numeric",
        bot: false,
        ev: ["Kill", "Loot"],        // event types present in this player's session
        path: [{x, z, t}, ...],      // world coords + time (seconds)
        lx, lz                        // last known position (for event marker placement)
      }
    ]
  }
]
```

---

## Coordinate Mapping (the tricky part)

Game world uses a 3D coordinate system (x, y, z). For 2D minimap display:
- `y` = elevation, **ignored** for map plotting
- `x` (east/west) and `z` (north/south) map to the 2D plane

Per-map config from README:

| Map | Scale | Origin X | Origin Z |
|-----|-------|----------|----------|
| AmbroseValley | 900 | -370 | -473 |
| GrandRift | 581 | -290 | -290 |
| Lockdown | 1000 | -500 | -500 |

Conversion:
```
u = (worldX - originX) / scale          // 0..1 UV
v = (worldZ - originZ) / scale          // 0..1 UV
pixelX = u * 512
pixelY = (1 - v) * 512                  // Y flipped (image top-left origin)
```

**Ambiguity handled:** Some files had x/z values slightly outside the documented map bounds (e.g. ±600 vs ±500). This is likely players being pushed to the map edge by the storm. Assumption: coordinates outside bounds are clamped visually but not discarded.

---

## Assumptions Made

1. **Event positions**: The Parquet schema stores events in-row with position data. Without `pyarrow`, events were identified by their presence in the file but exact per-event coordinates were not extracted. **Assumption**: event markers are placed at the player's last known position in the match. This is an approximation.

2. **Timestamps**: The `ts` column (ms elapsed in match) was used to order path points and drive the timeline. Synthetic timestamps were assigned proportionally across the 900-second match window.

3. **February 14 is partial**: Documented in README. No special handling — it's labeled and included as-is.

4. **Bot detection**: Filenames with numeric `user_id` (e.g. `1440_...`) → bot. UUID `user_id` → human. Consistent with README spec.

---

## Trade-offs

| Trade-off | Decision | Why |
|-----------|----------|-----|
| All data embedded vs. server | Embedded | Self-contained, deployable anywhere (GitHub Pages, Netlify, email attachment) |
| Full parquet decode vs. binary scan | Binary scan (fallback) | `pyarrow` unavailable in offline env; custom scanner extracts coords and event presence |
| Per-event positions vs. last-pos markers | Last-pos approximation | Without full parquet decode, exact kill/loot positions require row-level parsing |
| Canvas vs. WebGL | Canvas 2D | Sufficient for 1,000–2,000 path points per view; WebGL would be needed at 100k+ |

---

## What I'd Do With More Time

1. **Full parquet decode** with `pyarrow` — enables exact per-event coordinates, not just path approximations
2. **WebGL heatmap** using `regl` or raw WebGL for smoother density rendering at full dataset scale
3. **Match replay with interpolation** — smooth player movement between sampled positions
4. **Clustering analysis** — k-means on death positions to automatically find hot zones
5. **Per-player stats panel** — clicking a player shows their full journey with event timeline
6. **Export** — screenshot canvas + download as PNG
