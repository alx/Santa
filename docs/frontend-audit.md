# Frontend audit — Santa Xmas 2026 (2026-12-24)

Screenshots captured from the live local Hugo build before the redesign:

- `reports/xmas-2026-audit/before-desktop.png` (1280×900, full page)
- `reports/xmas-2026-audit/before-mobile.png` (390×844, full page)

## Findings (prioritized)

1. **Fixed tree overlaps content, especially on mobile.** `#tree img` is
   `position: fixed` with `z-index: -1`; at 390px wide the 1024px image sits
   behind text and makes contrast unpredictable.
2. **No visual hierarchy or card structure.** Receivers are a flat vertical
   list inside a Bootstrap 3 grid; the page has no clear title/hero, no
   receiver cards, and no affordance to open a personal page.
3. **Dated, low-contrast styling.** Black background with default Bootstrap
   controls and grey text; no festive theme, typography, or spacing system.
4. **Gift flow is visually bare.** Empty state is a plain italic sentence;
   wrapped/unwrapped states have no card styling or reveal feedback.
5. **No per-receiver destination.** All receivers share the single page, so a
   personal QR code has nowhere dedicated to land.
6. **Accessibility gaps.** No `<main>` landmark or skip link, no visible
   `:focus-visible` styles, errors are not announced (`role="alert"`), and
   inputs lack a clear associated hint.
7. **Unused assets shipped.** Bootstrap CSS/JS and glyphicon fonts are loaded
   but almost nothing uses them; the tree image is used as a fixed background.

## Fix list carried into the redesign

- Replace Bootstrap with a small custom stylesheet: festive night palette,
  gold/red accents, serif display headings, accessible contrast.
- Hero with title/intro + framed tree image; responsive receiver card grid.
- Dedicated receiver pages at `/xmas-2026/f/<id>/` generated from
  `data/friends.yaml` (Hugo content adapter).
- Polished gift wrapped/unwrapped cards, code form, empty state, and reveal
  animation (`prefers-reduced-motion` aware).
- Semantic landmarks, skip link, focus-visible rings, `role="alert"` errors,
  labelled code input.
- Drop unused Bootstrap assets; add per-receiver QR generation + print sheet.

## After redesign (2026-12-24)

- `reports/xmas-2026-audit/after-desktop.png`
- `reports/xmas-2026-audit/after-mobile.png`
- `reports/xmas-2026-audit/after-receiver-desktop.png`
- `reports/xmas-2026-audit/after-receiver-mobile.png`
- `reports/xmas-2026-audit/after-receiver-unwrapped.png` (test gift flow)

All 7 findings addressed: responsive hero/card layout (no overlap, no mobile
horizontal overflow), custom festive CSS, dedicated `/f/<id>/` pages, polished
gift/empty/reveal states, accessibility landmarks/focus/alert semantics, and
Bootstrap assets removed. Gift reveal tested with a temporary gift (wrong code
-> error, correct code -> reveal, persists on reload).
