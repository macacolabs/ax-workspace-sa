## Overview

Vercel is a developer-platform brand — the page is a deployment dashboard's marketing surface, written for engineers who already know the syntax. It earns that posture with one of the cleanest stark systems on the web: near-white `{colors.canvas-soft}` body background, ink-near-black `{colors.ink}` text, a 200-step gray scale that gives every divider, border, and disabled state its own deliberate step. The only place the brand introduces colour at marketing scale is the multi-stop mesh gradient (`{colors.gradient-develop-start}` → `{colors.gradient-preview-end}` → `{colors.gradient-ship-start}` → cyan / magenta / amber) that floats in atmospheric backdrops, never miniaturised to a swatch. That gradient is the entire decoration system.

Type is the second decisive voice. The brand's own custom geometric sans (Geist) carries display, body, button — everything narrative — at weight 600 for display, 500 for buttons, 400 for body. A matching monospaced face (Geist Mono) carries technical labels: terminal mockups, code blocks, sometimes filename captions. Headlines are sentence-case with aggressive negative letter-spacing (`-2.4px` at 48 px hero) — the brand never letter-spaces positively, never goes uppercase outside of mono labels.

Surfaces use a four-step ladder: `{colors.canvas}` (pure white for cards), `{colors.canvas-soft}` 98% (the page body), `{colors.canvas-soft-2}` 95% (occasional inset region), `{colors.primary}` (the deep ink-near-black used as the polarity-flipped band when a section needs the dark mode treatment). Shadows are exceptionally subtle — every elevated card carries a stacked shadow built from `0px 1px 1px #00000005` + `0px 2px 2px #0000000a` + an inset border. Cards never float on heavy drop-shadow; they sit on the page held by hairline + soft glow.

**Key Characteristics:**
- A single black-ink primary CTA `{colors.primary}` carries every conversion target, paired with white-on-white `button-secondary` for the secondary action. The brand uses 100 px pill shape for marketing CTAs and a tight 6 px square shape for in-app nav buttons.
- A multi-stop mesh gradient (cyan-blue-magenta-amber) is the only decorative chrome — used at hero scale and inside feature-band atmospheric backdrops. It is the brand.
- Every section eyebrow and small label uses the monospace face `{typography.caption-mono}` or `{typography.code}`; everything else is in the geometric sans.
- Subtle stacked-shadow elevation — three offsets layered with 4-12 % black opacity — never a single heavy drop-shadow.
- A complete 100–1000 gray + blue + red + amber + green + teal + purple + pink colour scale exists as a system token set, but the marketing surface uses only the `100`, `1000`, and `700`-level tones; the rest stay in the design-system tokens for in-product surfaces.
- An "Active CPU" pricing rhythm: `pricing-card` lays out 3-up on the pricing page with `pricing-card-featured` (Pro tier) polarity-flipped to `{colors.primary}` against white-card siblings.

## Colors

### Brand & Accent
- **Ink** (`{colors.primary}` — `#171717`): The single primary CTA color.
- **Cyan** (`{colors.cyan}` — `#50e3c2`): Signature mint-cyan in brand gradient.
- **Highlight Pink** (`{colors.highlight-pink}` — `#ff0080`): High-saturation gradient stop.
- **Violet** (`{colors.violet}` — `#7928ca`): Deep purple gradient start.
- **Link Blue** (`{colors.link}` — `#0070f3`): Primary link color.

### Surface
- **Canvas** (`{colors.canvas}` — `#ffffff`): Pure-white card surface.
- **Canvas Soft** (`{colors.canvas-soft}` — `#fafafa`): Default page background.
- **Canvas Soft 2** (`{colors.canvas-soft-2}` — `#f5f5f5`): Inset surface.
- **Hairline** (`{colors.hairline}` — `#ebebeb`): 1px dividers.
- **Hairline Strong** (`{colors.hairline-strong}` — `#a1a1a1`): Stronger divider.

### Text
- **Ink** (`{colors.ink}` — `#171717`): Headings and body on light surfaces.
- **Body** (`{colors.body}` — `#4d4d4d`): Secondary text.
- **Mute** (`{colors.mute}` — `#888888`): Lowest-priority text.
- **On Primary** (`{colors.on-primary}` — `#ffffff`): Text on primary surfaces.

### Brand Gradient
- **Develop** `#007cf0` → `#00dfd8`
- **Preview** `#7928ca` → `#ff0080`
- **Ship** `#ff4d4d` → `#f9cb28`

## Typography

### Font Family
1. **Geist** (substitute: Inter 400/500/600) — display, body, buttons
2. **Geist Mono** (substitute: JetBrains Mono 400) — code, eyebrows, labels

### Hierarchy

| Token | Size | Weight | Letter Spacing | Use |
|---|---|---|---|---|
| `display-xl` | 48px | 600 | -2.4px | Hero headline |
| `display-lg` | 32px | 600 | -1.28px | Section headlines |
| `display-md` | 24px | 600 | -0.96px | Card headlines |
| `display-sm` | 20px | 600 | -0.6px | Micro-headings |
| `body-lg` | 18px | 400 | 0 | Lead paragraphs |
| `body-md` | 16px | 400 | 0 | Default body |
| `body-sm` | 14px | 400 | -0.28px | Secondary body |
| `caption-mono` | 12px | 400 | 0 | Section eyebrows |
| `code` | 13px | 400 | 0 | Code blocks |

### Principles
- Negative tracking is part of the voice. Never revert to default tracking on display sizes.
- Sentence-case headlines, period-terminated.
- Mono for technical layer only (eyebrows, code). Never body paragraphs.
- Weight 600 is the display ceiling. Never 700+.

## Layout

### Spacing System (base 4px)
- `xs` 8px · `sm` 12px · `md` 16px · `lg` 24px · `xl` 32px · `2xl` 40px · `3xl` 48px

### Whitespace Philosophy
Large gaps between sections + tight interior. Never the other way around.

## Elevation

| Level | Shadow | Use |
|---|---|---|
| Level 1 | `0 0 0 1px #00000014` inset | Default card |
| Level 2 | `0px 1px 1px #00000005, 0px 2px 2px #0000000a` | Slightly elevated |
| Level 3 | `0px 2px 2px #0000000a, 0px 8px 8px -8px #0000000a` | Feature cards |
| Level 4 | `0px 2px 2px #0000000a, 0px 8px 16px -4px #0000000a` | Pricing cards |

## Shapes

| Token | Value | Use |
|---|---|---|
| `rounded.sm` | 6px | Nav buttons, inputs |
| `rounded.md` | 8px | Feature cards |
| `rounded.lg` | 12px | Pricing cards |
| `rounded.pill` | 100px | Marketing CTAs |
| `rounded.full` | 9999px | Icon buttons |

## Do's and Don'ts

### Do
- `#171717` for primary CTAs only.
- Sentence-case, period-terminated headlines with aggressive negative tracking.
- Stacked shadows (multiple small offsets + inset hairline).
- Mono face for code blocks and technical eyebrows only.
- Gradient at hero scale only — never miniaturised.

### Don't
- No all-caps headlines.
- No single heavy drop-shadow.
- No weight 700+ on geometric sans.
- No body paragraphs in mono face.
- No gradient reduced to single colour or icon scale.
