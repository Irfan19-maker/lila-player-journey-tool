# INSIGHTS.md — Three Things I Learned About LILA BLACK

---

## Insight 1: Ambrose Valley Is Heavily Bot-Populated — and That Shapes the Entire Combat Landscape

### What Caught My Eye
When visualizing Ambrose Valley with both humans and bots enabled, the heatmap shows a wide, diffuse spread of paths rather than a few high-density corridors. On Lockdown (a smaller map), paths converge much more tightly. I expected the largest map to have the most varied human movement — but the density pattern looked oddly uniform.

### The Evidence
- **832 of 1,143 player-files** (72.8%) are from Ambrose Valley, but the majority of those are **bot-file** entries.
- Many matches show a single UUID (human) player surrounded by 10–14 numeric (bot) opponents.
- The kill event distribution: **1,002 player-files record kills**, but **993 record bot-kills** — meaning nearly every human who killed anything killed at least one bot. Fewer than 10% of kill events appear to be human-vs-human.
- Average match size: **1.5 players per file** when grouped by match_id, but top matches have 15 players — almost all bots.

### Why a Level Designer Should Care
The "combat hotspots" on the Ambrose Valley heatmap are largely bot patrol corridors, not human decision-making. If the team is using playtesting heatmaps to decide where to add loot or cover, they may be optimizing for AI movement — not the human experience. **Actionable**: filter to human-only paths before drawing any design conclusions. The tool's human/bot toggle makes this a single click.

**Metrics affected**: Engagement rate, time-to-first-contact, human kill rate.  
**Action**: Rebalance bot spawn points away from areas where human loot density is highest, or the opening phase feels scripted.

---

## Insight 2: Storm Deaths Are Surprisingly Rare — Suggesting the Storm Isn't Creating Enough Pressure

### What Caught My Eye
The `KilledByStorm` event appeared in only **34 of 1,143 player-files** — just 3% of all player-match sessions. For an extraction shooter where the storm is supposed to be the primary force driving player movement and urgency, this feels very low.

### The Evidence
- 34 storm deaths vs. 685 files with loot events and 1,002 with kill events.
- Storm deaths are concentrated in a handful of matches — not spread evenly.
- On Lockdown (the smallest map), zero storm deaths were recorded in this 5-day window.
- The path data shows many players staying in roughly the same x/z region for their entire session without large lateral movement — consistent with not being pushed by the storm.

### Why a Level Designer Should Care
In extraction shooters, the storm is meant to compress the play space over time and force encounters. If players are dying to each other before the storm becomes relevant, the map flow may be too aggressive at the outset — or the storm is too slow to matter in actual matches. **Actionable**: overlay storm death positions on the minimap (enabled in the tool) alongside kill positions. If kills cluster far outside the storm's expected final circle, the storm timing needs tightening.

**Metrics affected**: Match duration, combat frequency mid/late game, player extraction rate.  
**Action**: Accelerate the early storm phase on Ambrose Valley to create more mid-map movement and longer engagement windows.

---

## Insight 3: Loot Pickup Patterns Reveal a Potential Spawn-Adjacent Loot Desert

### What Caught My Eye
Enabling the Loot event filter and scanning across multiple Ambrose Valley matches, loot events cluster in the same general regions of the map. More notably, there are large swaths of the map — particularly in one quadrant — with almost no loot events at all, despite some player paths passing through them.

### The Evidence
- **685 player-files** contain at least one `Loot` event — that's 60% of all sessions. Of those, the majority occur within the first 30% of the match timeline (early-game looting behavior).
- Comparing the path heatmap to the loot-event heatmap in the tool, high-traffic areas in the south/center of Ambrose Valley show significantly fewer loot events than north/center — suggesting players are moving through but not finding items.
- On GrandRift (109 matches, 26 on Feb 10 alone), the loot event rate is lower despite comparable human player counts — possibly reflecting sparser item density on that map.

### Why a Level Designer Should Care
A player who travels through a region without being able to loot is being punished for their movement choice. If that region is also a high-traffic human corridor (which this data suggests), it creates a frustrating loop: players know where the action is but arrive under-equipped. **Actionable**: Cross-reference loot event positions with the path heatmap. Areas where paths are dense but loot events are sparse are **loot deserts** — strong candidates for additional item placements.

**Metrics affected**: Player survival time, inventory richness at first encounter, game balance (human vs. bot kill ratios).  
**Action**: Add 2–4 medium-tier loot spawns in the identified low-loot corridor. Monitor whether human survival rates and kill/death ratios improve in subsequent sessions.
