# 🎮 Rob Run — Command Center + Knowledge Vault

A fan-made, **unofficial** companion for **[Rob Run](https://store.steampowered.com/)** (a multiplayer crime sandbox by **Kefir**). Two things in one repo:

1. **🖥️ Command Center app** — an offline dashboard with guides, cargo & collection trackers, a shipment **planner that auto-sorts the optimal route**, a **roulette planner**, and a **live server list + wipe timer**.
2. **📚 Obsidian vault** — ~48 deeply cross-linked notes: strategy, the full item database, all 34 collections, cargo locations, keys & tools, and more.

> ⚠️ Rob Run is in **Early Access** — payouts, prices, bonuses and the shipment tree change with patches. Everything here is cross-checked from community trackers but **verify precise figures in-game**.

---

## 🖥️ The Command Center app

Everything lives in **[`app/`](app/)**. It saves your progress to your own device (nothing is uploaded).

### Features
- **Dashboard** — live player count & server totals, your wipe timer, progress & net-worth tiles, quick calls.
- **Guides** — condensed, cross-checked strategy (beginner → solo → crew → late game).
- **Collections** — all **34 sets** with items (**pictures beside every name**), fence value, crate value & profit; tap to cycle *none → plan → packed*; booked profit rolls up to the dashboard. Includes a **farm checklist** auto-built from the sets you marked *plan* — every item to collect, de-duplicated and tickable.
- **Cargo** — what opens what (open / lockpick / key / mini-drill / drill / decoder) + every Lenny's barter.
- **Items** — searchable database of the **full item list** with **pictures**, filterable by category & rarity and sortable by price; click any item for a detail card (image, rarity, buy/sell, description).
- **Shipment & Progression Planner** — tick the unlocks you want; it **adds prerequisites and sorts them into an optimal route** (Best-ROI or Fastest/cheapest), with cumulative costs and progress tracking. Enter your **bankroll** and it highlights exactly which steps you can afford right now.
- **Shipment Tree** — the full **interactive unlock tree** like the reference site: **zoom, pan, and click any node** for its cost, tier, picture, and what it requires/unlocks. Filter by branch.
- **Roulette Planner** — enter your chip stack + risk appetite + goal; it **recommends the bet**, shows the **win %, payout and house edge**, highlights it on a roulette table, and prints a **sample play** (exact odds from the real wheel: 37 pockets, 2.7% edge, $200k cap). Includes a **10,000-session Monte-Carlo simulator** showing your real odds of hitting a target vs going bust.
- **Servers & Wipe** — **live server list** (age, 7-day life bar, "closes in" countdown) and a wipe timer you can set manually or by tracking a live server.
- **Settings** — **editable theme colours** (5 presets + custom pickers), export/import backup, and **Reset plan / Reset collections / Reset roulette / Reset wipe / Reset EVERYTHING**.

### ▶️ How to run it

**Option A — just open it (100% offline, zero install):**
Double-click **`app/index.html`**. Works in any modern browser. Offline it runs on a bundled snapshot (live servers, plus a sample of the item database & shipment tree). For the *full* 482-item list, the complete tree and item pictures, use Option B.

**Option B — live data launcher (recommended):**
Double-click **`app/Launch Rob Run Dashboard.bat`** (needs [Python](https://www.python.org/downloads/)). It starts a tiny local server that **proxies the live server/player data, the full item database, the full shipment tree and the item images** (bypassing the browser's cross-site block) and opens the app automatically. It **caches that data on first run**, so after one online launch the full app — pictures included — keeps working offline. Close the console window to stop it.

**Option C — standalone .exe (no Python needed to run):**
Double-click **`app/Build standalone EXE.bat`** once to build `app/dist/RobRunDashboard.exe` (needs Python + internet for the one-time build). After that, the `.exe` runs the live launcher on its own.

> **About the images/visuals:** the interface chrome (logo, roulette table, rarity badges, layout) is hand-authored **SVG/CSS** — sharp at any resolution and fully offline. **Item pictures** are the real game icons, loaded **live from MetaForge's public image CDN** by the launcher and cached locally on first run; this repository deliberately does **not** bundle or redistribute the game's copyrighted item art. Live game *data* is likewise read from MetaForge's public endpoints (see credits).

---

## 📚 The Obsidian vault

Open this whole folder as a vault in **[Obsidian](https://obsidian.md)** (*Open folder as vault*), then start at **`Home.md`**. Highlights:

- **Strategy:** Solo/Crew cheat-sheets, Group Play, Progression, Passive Income, Key Runs, Selling Safely, Scouting, Notoriety.
- **Economy:** All 34 Collections, Collections & Packing, Collection Items by Rarity & Location, Cargo Locations.
- **Full item database (482 items):** `Items Database.md` + per-category `DB - *.md` notes (Weapons, Valuables, Base Building, Keys & Tools, …).
- **Places:** Looty Bay, the bank-vault guide, Lenny's Motel roulette & barters.

---

## 🙏 Credits & sources

This project would not exist without the Rob Run community's data trackers. Huge thanks to:

- **[MetaForge](https://metaforge.app/rob-run)** — the full item database (prices, rarity, categories) **and** the live server/player endpoints the app reads.
- **[robrun.pro](https://robrun.pro)** — per-item drop locations ("where to find & how to get") and authoritative item names.
- **[robrunstatus.com](https://robrunstatus.com)** — interactive map (locked doors + safes) and the collection table.
- **[lootybay.eu](https://lootybay.eu)** — collections & cargo references.
- **[robruncompanion.com](https://robruncompanion.com)**, **[timesaver.gg](https://timesaver.gg)**, **[robrunwiki.net](https://robrunwiki.net)**, **robrungg.wiki**, **games.gg** — cross-checked collection, barter, roulette, map and strategy data.
- And the many community guides listed in **`Sources.md`**.

**Rob Run** and all game content, names and art are © **Kefir**. This is an unofficial fan project, not affiliated with or endorsed by Kefir. No game assets are redistributed here. If you're a listed source and want a change to how you're credited or linked, open an issue.

---

*Last updated: 2026-12-14 · Early Access data — verify in-game.*
