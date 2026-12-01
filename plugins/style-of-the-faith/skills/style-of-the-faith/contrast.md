# Contrast

Which text colors may sit on which grounds under WCAG 2.2 AA. Every ratio is
computed from the hex values in [palette.md](palette.md) with the WCAG relative
luminance formula. If a hex value changes, recompute this file.

## Thresholds

- **Body text:** 4.5:1 or better.
- **Large text:** 3:1 or better. Large means at least 18pt (24px) regular, or
  14pt (about 18.7px) bold.
- **Non-text:** 3:1 for chart marks, icons, focus rings, and the borders of
  controls, against whatever they sit on. Chart series that fall short are
  handled by the outline, label, and gap rules under "Chart series order" in
  [palette.md](palette.md).

Ratios are not rounded. A pair at 4.497 fails body text. Two pairs fall just
short like this: Crémant Gold on Well-Watered Plant (4.497) and Antiquities
Alabaster on Radiator Rust (4.498).

## Groups used below

- **Whites:** Pure White, Antiquities Alabaster, Museum Ivory
- **Pale tints:** Warm White Light, Parchment Crease, Unread Pages,
  Unapologetic Blush, Ginger Ale, Overwatered Mint, First Light, Cold Ash
  Lavender, Flake Salt White
- **Pastels:** Crémant Gold, Candlelight, Faded Verdigris

The other light swatches are named one by one.

## Light text on dark grounds

These 14 swatches are the dark grounds: each takes at least Pure White as body
text. They are ordered darkest first, and the set of light text colors that
pass gets smaller going down the table.

| Ground | Hex | Body text | Large text only |
| --- | --- | --- | --- |
| Pure Black | `#000000` | All 29 light swatches | |
| Mr. Tux Black | `#1F1F1F` | All 29 light swatches except the three at right | Camel Cashmere Coat, Threshold Cobblestone, Hearthstone |
| Longest Night | `#003271` | Whites, pale tints, pastels, Filament Amber, Millennial Grey, South-Facing Fern, The Giant Peach, Plaster Cast Rose, Museum Porcelain, Hour Before Dusk, Second Cup Crema | Rosemary Garnish, Soul Ginger, Illuminated Brass, Camel Cashmere Coat, Threshold Cobblestone, Hearthstone |
| Speakeasy Crimson | `#8E0A26` | Whites, pale tints, pastels, Filament Amber, Millennial Grey, South-Facing Fern, The Giant Peach, Plaster Cast Rose | Museum Porcelain, Hour Before Dusk, Second Cup Crema, Rosemary Garnish, Soul Ginger, Illuminated Brass |
| Shadow Plum | `#593D5C` | Whites, pale tints, pastels, Filament Amber, Millennial Grey, South-Facing Fern, The Giant Peach, Plaster Cast Rose | Museum Porcelain, Hour Before Dusk, Second Cup Crema, Rosemary Garnish, Soul Ginger, Illuminated Brass |
| Lamplighters' Charcoal | `#4A4A4A` | Whites, pale tints, pastels, Filament Amber, Millennial Grey, South-Facing Fern, The Giant Peach | Plaster Cast Rose, Museum Porcelain, Hour Before Dusk, Second Cup Crema, Rosemary Garnish, Soul Ginger |
| Library Oak | `#644C31` | Whites, pale tints, pastels, Filament Amber, Millennial Grey, South-Facing Fern | The Giant Peach, Plaster Cast Rose, Museum Porcelain, Hour Before Dusk, Second Cup Crema |
| Vestment Navy | `#335384` | Whites, pale tints, pastels, Filament Amber, Millennial Grey | South-Facing Fern, The Giant Peach, Plaster Cast Rose, Museum Porcelain, Hour Before Dusk, Second Cup Crema |
| College Ivy Vine | `#345C5A` | Whites, pale tints, pastels, Filament Amber, Millennial Grey | South-Facing Fern, The Giant Peach, Plaster Cast Rose, Museum Porcelain |
| Dusk Violet | `#724B75` | Whites, pale tints, pastels | Filament Amber, Millennial Grey, South-Facing Fern, The Giant Peach, Plaster Cast Rose, Museum Porcelain |
| Patinaed Filament | `#3E6B6A` | Whites, pale tints, pastels | Filament Amber, Millennial Grey, South-Facing Fern, The Giant Peach |
| Well-Watered Plant | `#397249` | Whites, pale tints | Pastels, Filament Amber, Millennial Grey, South-Facing Fern, The Giant Peach |
| Absinthe Coupe | `#4A7C7B` | Whites | Pale tints, pastels |
| Radiator Rust | `#B85C38` | Pure White | Antiquities Alabaster, Museum Ivory, pale tints, pastels |

Filament Amber is body text on the nine grounds from Pure Black through College
Ivy Vine, Longest Night among them. On Dusk Violet it falls to 4.43.

## Dark text on light grounds

The other 29 swatches are light grounds and take dark text. The dark text
colors, darkest first, are Pure Black, Mr. Tux Black, Longest Night, Speakeasy
Crimson, Shadow Plum, Lamplighters' Charcoal, Library Oak, Vestment Navy,
College Ivy Vine, Dusk Violet, Patinaed Filament, Well-Watered Plant, Absinthe
Coupe, Radiator Rust. "Through" below means every color from Pure Black down to
the one named, in that order.

| Ground | Body text | Large text only |
| --- | --- | --- |
| Pure White | All 14 | |
| Antiquities Alabaster, Museum Ivory | Through Absinthe Coupe | Radiator Rust |
| Pale tints | Through Well-Watered Plant | Absinthe Coupe, Radiator Rust |
| Pastels | Through Patinaed Filament | Well-Watered Plant, Absinthe Coupe, Radiator Rust |
| Filament Amber, Millennial Grey | Through College Ivy Vine | Dusk Violet, Patinaed Filament, Well-Watered Plant |
| South-Facing Fern | Through Library Oak | Vestment Navy, College Ivy Vine, Dusk Violet, Patinaed Filament, Well-Watered Plant |
| The Giant Peach | Through Lamplighters' Charcoal | Library Oak, Vestment Navy, College Ivy Vine, Dusk Violet, Patinaed Filament, Well-Watered Plant |
| Plaster Cast Rose | Through Shadow Plum | Lamplighters' Charcoal, Library Oak, Vestment Navy, College Ivy Vine, Dusk Violet |
| Museum Porcelain | Through Longest Night | Speakeasy Crimson through Dusk Violet |
| Hour Before Dusk, Second Cup Crema | Through Longest Night | Speakeasy Crimson through Vestment Navy |
| Rosemary Garnish, Soul Ginger | Pure Black, Mr. Tux Black | Longest Night through Lamplighters' Charcoal |
| Illuminated Brass | Pure Black, Mr. Tux Black | Longest Night, Speakeasy Crimson, Shadow Plum |
| Camel Cashmere Coat, Threshold Cobblestone, Hearthstone | Pure Black | Mr. Tux Black, Longest Night |

Mr. Tux Black, the body text role, passes on every light ground except the last
row. Text set on those three mid-tones should be Pure Black, or large.

Hearthstone, Threshold Cobblestone, and Camel Cashmere Coat also take the whites
and pale tints at large sizes only (3.06 to 4.07).
Illuminated Brass takes Pure White at large sizes, at exactly 3.0.
