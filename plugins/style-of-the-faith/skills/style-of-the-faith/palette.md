# Palette

Transcribed from the "Colors of the Faith" sheet of `Style of the Faith.xlsx`.
Each column of the sheet is a family; steps run lightest (1) to darkest (4).
Neutrals continue to step 7.

Contrast is the WCAG ratio against Parchment Crease (`#F4EFE6`), the default
page. 4.5 or higher is safe for body text, 3.0 or higher for large text and
graphical marks only. For any other pair of swatches, see
[contrast.md](contrast.md).

## Neutrals

| Step | Name | Hex | Contrast |
| --- | --- | --- | --- |
| 1 | Pure White | `#FFFFFF` | 1.2 |
| 2 | Flake Salt White | `#ECECEC` | 1.0 |
| 3 | Millennial Grey | `#CCCCCC` | 1.4 |
| 4 | Threshold Cobblestone | `#808285` | 3.4 |
| 5 | Lamplighters' Charcoal | `#4A4A4A` | 7.7 |
| 6 | Mr. Tux Black | `#1F1F1F` | 14.4 |
| 7 | Pure Black | `#000000` | 18.3 |

## Papers

Grounds and surfaces. Not ordered by darkness.

| Name | Hex |
| --- | --- |
| Antiquities Alabaster | `#FFFEFA` |
| Museum Ivory | `#FFFDF3` |
| Parchment Crease | `#F4EFE6` |
| Warm White Light | `#FFF5D1` |

## Hue families

| Family | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| Brown | Unread Pages `#F7EFE8` | Second Cup Crema `#C49A6C` | Camel Cashmere Coat `#A67C52` | Library Oak `#644C31` |
| Red | Unapologetic Blush `#FAEDED` | Plaster Cast Rose `#DCA8A3` | Hearthstone `#BE645A` | Speakeasy Crimson `#8E0A26` |
| Orange | Ginger Ale `#FCE4D6` | The Giant Peach `#F4B084` | Soul Ginger `#E27D60` | Radiator Rust `#B85C38` |
| Gold | Candlelight `#F2E0B6` | Crémant Gold `#FFE37D` | Filament Amber `#FEC500` | Illuminated Brass `#BD8D23` |
| Green | Overwatered Mint `#EAF4EC` | South-Facing Fern `#A8CDB1` | Rosemary Garnish `#67A776` | Well-Watered Plant `#397249` |
| Teal | Faded Verdigris `#CDE5E1` | Absinthe Coupe `#4A7C7B` | Patinaed Filament `#3E6B6A` | College Ivy Vine `#345C5A` |
| Blue | First Light `#E6EEF5` | Museum Porcelain `#91B2D5` | Vestment Navy `#335384` | Longest Night `#003271` |
| Purple | Cold Ash Lavender `#F6EDF7` | Hour Before Dusk `#B49CB6` | Dusk Violet `#724B75` | Shadow Plum `#593D5C` |

Step 1 of each family is a tint for backgrounds, callouts, and table banding.
Steps 2 and 3 are for fills and chart marks. Step 4 is for text and strong
marks.

## Chart series order

For categorical data on a paper ground, assign in this order and stop adding
hues before you run out of meaning. Past five series, group or facet instead.

1. Vestment Navy `#335384`
2. Filament Amber `#FEC500`
3. Hearthstone `#BE645A`
4. Rosemary Garnish `#67A776`
5. Dusk Violet `#724B75`
6. Camel Cashmere Coat `#A67C52`

Series marks need 3:1 against the chart ground. On Parchment Crease, Filament
Amber (1.39) and Rosemary Garnish (2.49) fall short; the other four pass.
Handle any series below 3:1 one of two ways:

- **Outline it.** Give bars, areas, slices, and points a 1 to 1.5px stroke in
  the step-4 swatch of the same family, such as Well-Watered Plant for Rosemary
  Garnish. Gold's step 4, Illuminated Brass, is too light (2.6), so Filament
  Amber takes Mr. Tux Black.
- **Label it directly.** Name every series on the chart itself, or give the
  values in an accompanying table. Then the colors no longer carry the meaning
  alone. Lines and small points can't take a useful outline, so a line or
  scatter series below 3:1 must be labeled.

Separate adjacent marks, such as stacked segments, touching bars, and pie
slices, with a 1px Parchment Crease gap. Neighboring series can be nearly the
same lightness (Hearthstone and Rosemary Garnish are 1.43:1 against each other),
and the gap keeps their boundary visible.

For sequential data, run one family from step 1 to step 4. For diverging data,
pair Blue and Orange through a Parchment Crease midpoint.
