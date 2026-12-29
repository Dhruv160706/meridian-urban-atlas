# MERIDIAN — Design System & Direction (`DESIGN.md`)

## Research Synthesis (Firecrawl)
- **Material 3** (`m3.material.io`): Shared semantic design tokens instead of hardcoded values; expressive spring/eased motion driven by tokens.
- **Apple HIG** (`developer.apple.com/design/human-interface-guidelines/materials`): Translucent glass materials preserve spatial place while maintaining clear foreground hierarchy; brief, purposeful, cancellable motion.
- **WAI-ARIA APG & WCAG 2.2 AA** (`w3.org/WAI/ARIA/apg/patterns/tabs/`, `dequeuniversity.com/resources/wcag-2.2/`): Clear tab keyboard interaction, focus management inside modal dialogs, minimum 24px (44px touch target) interactive areas, and visible focus appearance.
- **web.dev Core Web Vitals** (`web.dev/articles/vitals`): LCP ≤ 2.5s, INP ≤ 200ms, CLS ≤ 0.1; prefer GPU-composited `transform` and `opacity`.
- **Product References** (*Felt*, *Mapbox Studio*): Full-bleed canvas workspace with floating frosted HUD controls, crisp semantic accent colors per data layer, zero unnecessary chrome.

## 3 Directions Considered
1. **Cartographic Paper** — Warm parchment, serif headings, muted forest ink. *(Rejected: too similar to legacy NagarLens and loses contrast on dark technical diagrams.)*
2. **Brutalist Data Grid** — Pure black/white, 0px radius, harsh borders. *(Rejected: fatiguing for long studio/curriculum browsing and weakens category scanability.)*
3. **Midnight Blueprint Studio *(CHOSEN)*** — Deep navy-obsidian canvas (`#070b14`) + crisp daylight mode (`#f1f5fb`), luminous blueprint map & CAD dot-grid calculators, Space Grotesk + Inter + JetBrains Mono, and distinct high-contrast accent hues per module.

## Signature Visual Idea
**Blueprint Precision**: Every screen pairs a quiet architectural surface with **one** luminous semantic accent and crisp hairline borders (`--line`), so data, maps, and CAD diagrams pop with zero visual clutter.

## Core Tokens (`frontend/urbanos.css`)
- **Surfaces (Dark):** `--bg: #070b14`, `--bg-elev: #0d1322`, `--card: #101728`, `--card-hover: #141e33`
- **Surfaces (Light):** `--bg: #f1f5fb`, `--bg-elev: #e7eef8`, `--card: #ffffff`, `--card-hover: #f8fbff`
- **Typography:** Display `Space Grotesk`, UI `Inter`, Mono `JetBrains Mono` (`tabular-nums`). Scale: `--fs-2xs: 10.5px`, `--fs-xs: 11.5px`, `--fs-sm: 12.5px`, `--fs-md: 14px`, `--fs-lg: 18px`, `--fs-xl: 26px`.
- **Spacing:** `--sp-1: 4px`, `--sp-2: 8px`, `--sp-3: 12px`, `--sp-4: 16px`, `--sp-5: 20px`, `--sp-6: 24px`.
- **Radii:** `--r-sm: 8px`, `--r-md: 12px`, `--r-lg: 16px`, `--r-pill: 999px`.
- **Motion:** `--dur-fast: 150ms`, `--dur-med: 240ms`, `--dur-slow: 420ms`, `--ease: cubic-bezier(0.22, 1, 0.36, 1)`. All transitions honor `prefers-reduced-motion: reduce`.
- **Accessibility:** Unified `--focus-ring: 0 0 0 2px var(--bg), 0 0 0 4px var(--c-atlas)`; touch targets `min-height: 44px` on `max-width: 860px` / coarse pointers.
