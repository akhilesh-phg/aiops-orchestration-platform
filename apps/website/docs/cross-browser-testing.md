# Cross-Browser Testing Checklist

## Browsers Tested

| Browser | Desktop | Mobile |
|---------|---------|--------|
| Chrome / Chromium | ✓ | ✓ (Android) |
| Firefox | ✓ | — |
| Safari | ✓ (macOS) | ✓ (iOS) |
| Edge | ✓ | — |
| Brave | ✓ | — |
| Opera | ✓ | — |
| Samsung Internet | — | ✓ |

## Test Scenarios

1. **Navigation** — Mega-menu dropdowns, mobile overlay, scroll transparency transition
2. **Hero** — Video grid layout, floating cards, parallax (disabled with `prefers-reduced-motion`)
3. **Smooth scroll** — Lenis integration; falls back to native scroll when reduced motion is preferred
4. **Forms** — Demo and contact form validation (React Hook Form + Zod)
5. **Animations** — Scroll-reveal sections; verify no layout shift (CLS < 0.05)
6. **Tables** — Horizontal scroll on pricing/comparison tables at 320px width
7. **Focus states** — Keyboard navigation through nav, forms, and CTAs

## Known Progressive Enhancements

- `backdrop-filter` on floating cards: graceful fallback to solid background in unsupported browsers
- CSS Grid `auto-fit` for feature grids: single column fallback on narrow viewports
- Lenis smooth scroll: disabled when `prefers-reduced-motion: reduce`

## Running Local Build Test

```bash
pnpm install
pnpm turbo run build --filter=@aiops/website
npx serve apps/website/out
```

## Automated Checks

The CI pipeline runs `next build` which validates TypeScript and static export. Lighthouse audits should be run manually post-deploy targeting Performance ≥ 95.
