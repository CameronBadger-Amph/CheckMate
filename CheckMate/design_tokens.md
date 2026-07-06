# CheckMate — Design Tokens
# Visual language reference for future projects
# Generated: 2026-06-15

---

## Identity

- **Product name:** CheckMate
- **Favicon:** Rook chess piece in profile, SVG, rendered in --color-accent on dark background
- **Wordmark:** `Check` in --color-text-primary + `Mate` in --color-accent, Chivo 700, uppercase

---

## Color palette

| Token                | Hex       | Role                                                      |
|----------------------|-----------|-----------------------------------------------------------|
| --color-base         | #070707   | True base — page background                               |
| --color-surface-1    | #0e0e0e   | App chrome, topbar, sidebar                               |
| --color-surface-2    | #141414   | Cards, panels, form backgrounds                           |
| --color-surface-3    | #1c1c1c   | Raised elements, stat blocks, table headers               |
| --color-border       | #1e1e1e   | Default borders                                           |
| --color-border-mid   | #2a2a2a   | Hover borders, dividers                                   |
| --color-text-primary | #e8e8e8   | Primary text                                              |
| --color-text-muted   | #888888   | Secondary text, metadata                                  |
| --color-text-dim     | #555555   | Labels, placeholders, nav inactive                        |
| --color-accent       | #437C90   | Teal — topbar rule, favicon, focus rings, info, histogram peak |
| --color-red          | #A24936   | Active / checked out / unavailable                        |
| --color-yellow       | #E1CE7A   | Warning / overdue / caution                               |
| --color-green        | #6DA34D   | Available / returned / confirmed / ok                     |

### Color usage rules
- **Red** → anything open, active, checked out, or unavailable
- **Yellow** → warnings only (overdue, conflicts, caution states)
- **Green** → available, returned, confirmed, resolved
- **Teal/Blue** → accent, informational, recurring badges, focus state, histogram highlight
- **Crosshatch** (grey diagonal lines on --color-surface-3 base) → broken, missing, out of commission

### Semantic background tints (for badges and cells)
| State     | Background | Border    | Text      |
|-----------|------------|-----------|-----------|
| Active/out| #2a0f0a    | #3d1a12   | #A24936   |
| Available | #162310    | #244018   | #6DA34D   |
| Warning   | #2a2510    | #3d3618   | #E1CE7A   |
| Info/recur| #0d1e26    | #1a3a4a   | #437C90   |
| Neutral   | #1a1a1a    | #2a2a2a   | #888888   |

### Availability grid cells (full saturation)
| State     | Background | Border    |
|-----------|------------|-----------|
| Available | #6DA34D    | #5a8f3d   |
| Checked out| #A24936   | #8a3a2a   |
| Partial   | #E1CE7A    | #c8b860   |
| OOS/broken| diagonal grey hatch (see CSS below) |

```css
/* Crosshatch pattern */
background-image: repeating-linear-gradient(
  45deg,
  #3a3a3a 0, #3a3a3a 1px,
  #1e1e1e 0, #1e1e1e 50%
);
background-size: 7px 7px;
border: 1px solid #2a2a2a;
```

---

## Typography

| Token              | Value                                      |
|--------------------|--------------------------------------------|
| --font-primary     | 'Chivo', sans-serif                        |
| --font-google-url  | https://fonts.googleapis.com/css2?family=Chivo:wght@400;500;700&display=swap |

### Type scale

| Role              | Size  | Weight | Letter-spacing | Transform  | Color              |
|-------------------|-------|--------|----------------|------------|--------------------|
| Brand / wordmark  | 14px  | 700    | -0.01em        | uppercase  | --color-text-primary + accent span |
| Nav items         | 11px  | 500    | 0.04em         | uppercase  | --color-text-dim (active: accent) |
| Section labels    | 10px  | 500    | 0.10em         | uppercase  | --color-text-dim   |
| Table headers     | 10px  | 500    | 0.06em         | uppercase  | --color-text-dim   |
| Stat label        | 10px  | 500    | 0.10em         | uppercase  | --color-text-dim   |
| Stat value        | 28px  | 700    | -0.02em        | none       | varies by semantic color |
| Body / table cell | 13px  | 400    | normal         | none       | --color-text-primary |
| Secondary / meta  | 12px  | 400    | normal         | none       | --color-text-muted |
| Hint / caption    | 10px  | 400    | normal         | none       | #444444            |
| Monospace (IDs)   | 11px  | 400    | normal         | none       | #8a8a8a, tabular-nums |
| Badge text        | 10px  | 700    | 0.06em         | uppercase  | semantic color     |
| Form labels       | 10px  | 500    | 0.08em         | uppercase  | --color-text-dim   |
| Form values       | 13px  | 400    | normal         | none       | --color-text-primary |

---

## Spacing

| Token          | Value | Usage                                      |
|----------------|-------|--------------------------------------------|
| --space-xs     | 3px   | Cell gaps, tight internal padding          |
| --space-sm     | 6px   | Badge padding vertical, small gaps         |
| --space-md     | 8px   | Table cell padding, form row gaps          |
| --space-lg     | 12px  | Card internal padding, form grid gaps      |
| --space-xl     | 18px  | Panel padding, section margins             |
| --space-2xl    | 28px  | Between major sections                     |

---

## Border radius

| Token          | Value | Usage                                      |
|----------------|-------|--------------------------------------------|
| --radius-xs    | 3px   | Badges, small chips                        |
| --radius-sm    | 5px   | Form inputs, dropdowns, small buttons      |
| --radius-md    | 6px   | Cards, panels, table wrappers, buttons     |
| --radius-lg    | 8px   | Major cards, modal dialogs                 |
| --radius-full  | 50%   | Modal icon circles, avatars                |

---

## Borders

- Default: `1px solid #1e1e1e` (--color-border)
- Hover / emphasis: `1px solid #2a2a2a` (--color-border-mid)
- Focus / active: `1px solid #437C90` (--color-accent)
- Topbar accent rule: `border-bottom: 2px solid #437C90`
- Table row divider: `border-bottom: 1px solid #141414` (--color-surface-2)

---

## Component patterns

### Topbar
```css
background: #0e0e0e;
border-bottom: 2px solid #437C90;
padding: 11px 18px;
display: flex;
align-items: center;
gap: 12px;
```

### Stat card
```css
background: #1c1c1c;
padding: 14px 16px;
/* no border-radius — stat cards butt up against each other with 2px gap */
```

### Table wrapper
```css
background: #141414;
border: 1px solid #1e1e1e;
border-radius: 6px;
overflow: hidden;
```

### Form card
```css
background: #141414;
border: 1px solid #1e1e1e;
border-radius: 8px;
padding: 18px;
```

### Button — primary (confirm/action)
```css
background: #162310;
border: 1px solid #244018;
color: #6DA34D;
border-radius: 5px;
padding: 7px 14px;
font-family: 'Chivo', sans-serif;
font-size: 12px;
font-weight: 500;
```

### Button — danger (return/delete)
```css
background: #2a0f0a;
border: 1px solid #3d1a12;
color: #A24936;
```

### Button — default
```css
background: #141414;
border: 1px solid #2a2a2a;
color: #e8e8e8;
```

### Badge
```css
display: inline-block;
font-size: 10px;
font-weight: 700;
padding: 3px 9px;
letter-spacing: 0.06em;
text-transform: uppercase;
border-radius: 3px;
```

### Modal
```css
background: #141414;
border: 1px solid #1e1e1e;
border-radius: 8px;
padding: 22px;
width: 360px; /* max */
```

### Custom time picker button
```css
background: #0e0e0e;
border: 1px solid #2a2a2a;
border-radius: 5px;
padding: 9px 11px;
font-size: 13px;
font-family: 'Chivo', sans-serif;
color: #e8e8e8;
display: flex;
align-items: center;
gap: 8px;
width: 100%;
/* on hover/open: border-color: #437C90 */
```

### Time list scroll
```css
background: #0e0e0e;
border: 1px solid #1e1e1e;
border-radius: 4px;
max-height: 150px;
overflow-y: auto;
/* items: padding 6px 10px, font-size 12px */
/* selected item: background #0d1e26, color #437C90, font-weight 500 */
/* scrollbar: width 4px, thumb #2a2a2a */
```

---

## Favicon SVG (rook chess piece)

```svg
<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 20 20" fill="none">
  <!-- battlements -->
  <rect x="5"    y="2" width="2.2" height="3"   rx=".4" fill="#437C90"/>
  <rect x="8.9"  y="2" width="2.2" height="3"   rx=".4" fill="#437C90"/>
  <rect x="12.8" y="2" width="2.2" height="3"   rx=".4" fill="#437C90"/>
  <!-- battlement base -->
  <rect x="5"    y="4.5" width="10"  height="2"   rx=".4" fill="#437C90"/>
  <!-- body -->
  <rect x="6.2"  y="6.5" width="7.6" height="5.5" rx=".5" fill="#437C90"/>
  <!-- base taper top -->
  <rect x="5"    y="12"  width="10"  height="1.5" rx=".3" fill="#437C90"/>
  <!-- base -->
  <rect x="4"    y="13.5" width="12" height="2.5" rx=".5" fill="#437C90"/>
  <!-- foot -->
  <rect x="3.5"  y="16"  width="13" height="2"   rx=".4" fill="#437C90"/>
</svg>
```

To use as a browser favicon, save as `favicon.svg` in the project root and link:
```html
<link rel="icon" type="image/svg+xml" href="/static/favicon.svg">
```

---

## Full CSS variable block (copy into any new project)

```css
:root {
  /* Backgrounds */
  --color-base:      #070707;
  --color-surface-1: #0e0e0e;
  --color-surface-2: #141414;
  --color-surface-3: #1c1c1c;

  /* Borders */
  --color-border:    #1e1e1e;
  --color-border-mid:#2a2a2a;

  /* Text */
  --color-text-primary: #e8e8e8;
  --color-text-muted:   #888888;
  --color-text-dim:     #555555;

  /* Semantic */
  --color-accent:  #437C90;
  --color-red:     #A24936;
  --color-yellow:  #E1CE7A;
  --color-green:   #6DA34D;

  /* Typography */
  --font-primary: 'Chivo', sans-serif;

  /* Spacing */
  --space-xs:  3px;
  --space-sm:  6px;
  --space-md:  8px;
  --space-lg:  12px;
  --space-xl:  18px;
  --space-2xl: 28px;

  /* Radius */
  --radius-xs:   3px;
  --radius-sm:   5px;
  --radius-md:   6px;
  --radius-lg:   8px;
  --radius-full: 50%;
}
```
