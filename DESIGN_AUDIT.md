# MERIDIAN — Design Audit (Baseline Before `design-upgrade`)

Date: 2026-12-27  
Live URL: `http://127.0.0.1:8766/`  
Audited viewports: Desktop `1440×940` and Phone `412×915` (Chromium headless).

## Purpose, Users & Primary Tasks
- **Purpose:** Spatial intelligence atlas, live planning news/research pulse, school/lab/curriculum network, dataset vault, and 16 interactive urban planning calculators.
- **Users:** Urban planning students (B.Plan/M.Plan), faculty & studio mentors, civic researchers, and municipal practitioners.
- **Main tasks:** Explore global cities/projects on the Atlas map; scan live urban news & research; compare planning schools, labs (incl. AMRUT 2.0), and transcribed subjects by domain; search 1,652 spatial datasets; run & export technical planning calculations (FAR, NACTO ROW, Water Sankey, Shadow, PHPDT, Land-Use, RWH, etc.).

## Baseline Scores (Strict, out of 10)

| Screen | Hierarchy | Type | Colour | Spacing | Nav | Motion | States | A11y | Speed | Avg |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **Atlas (Map)** | 8.5 | 7.5 | 8.5 | 8.0 | 8.0 | 8.0 | 6.5 | 6.5 | 8.0 | **7.7** |
| **Pulse (News/Projects)** | 8.5 | 8.0 | 8.5 | 8.0 | 8.0 | 8.0 | 6.5 | 6.5 | 8.5 | **7.8** |
| **Network (Schools/Subjects)** | 8.0 | 7.5 | 8.5 | 7.5 | 8.0 | 7.5 | 6.5 | 6.5 | 8.0 | **7.6** |
| **Vault (Datasets)** | 8.5 | 8.0 | 8.5 | 8.0 | 8.0 | 7.5 | 6.5 | 6.5 | 8.5 | **7.8** |
| **Models (16 Calculators)** | 9.0 | 8.0 | 9.0 | 8.5 | 8.0 | 8.0 | 7.0 | 7.0 | 8.5 | **8.1** |
| **Desk (Pins/Queue)** | 7.5 | 7.5 | 8.0 | 7.5 | 7.5 | 7.0 | 6.0 | 6.5 | 8.5 | **7.3** |

## Priority Issues Found
1. **P0 — Accessibility (`:focus-visible` & Touch Targets):**
   - No unified `:focus-visible` ring token; inputs/sliders suppress `outline: none`.
   - Interactive controls on phone (`uo-chip` 27px, `uo-btn-sm` 28px, `uo-preset-btn` 27px, `uo-lpill` 28px) fall below the 44px touch-target standard on coarse pointers.
2. **P0 — Design Token Discipline:**
   - Spacing, radii, font sizes, and transition durations are hardcoded in dozens of places instead of referencing shared CSS tokens (`--sp-*`, `--r-*`, `--fs-*`, `--dur-*`).
3. **P1 — Component States:**
   - Missing explicit `:active` (pressed) feedback, `:disabled` / `[aria-disabled]` styles, `.uo-skeleton` loading shimmer, and semantic `.uo-state-error` / `.uo-state-success` alert banners.
4. **P1 — Mobile Safe Area & Navigation Clarity:**
   - Mobile bottom nav needs `env(safe-area-inset-bottom)` padding and clear active indicator pill.
   - Sub-10px monospace labels (`9px–9.5px`) reduce readability on phones; raise floor to `10.5px`.
5. **P2 — Motion Token Consolidation:**
   - Normalize scattered `0.14s–0.36s` timings into `--dur-fast` (150ms), `--dur-med` (240ms), `--dur-slow` (420ms) animating `transform` and `opacity`.
6. **P2 — Desk & Keyboard Polish:**
   - Strengthen `Desk` empty/action hierarchy and add `aria-current="page"` visual polish on active top nav tabs.
