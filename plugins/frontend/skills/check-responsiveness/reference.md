# Widths and device settings

## Default widths

| Width | Why it is in the list |
| --- | --- |
| 320 | WCAG 1.4.10 Reflow defines the test width (320 CSS px, equal to 400% zoom on a 1280px window). Also the iPhone SE 1st generation and the smallest real devices. |
| 360 | The most common low-cost Android width: 360x800 is second in worldwide mobile usage, and 360x780 is sixth. Most budget Samsung, Xiaomi, and Motorola phones report 360. Treat this as the primary phone target. |
| 375 | iPhone SE 2nd and 3rd generation, iPhone 12 and 13 mini, and older iPhones. |
| 390 | iPhone 12 to 15 standard; 390x844 is fourth worldwide. |
| 414 | 414x896 (iPhone XR and 11) is first worldwide on Statcounter. It also approximates larger Android phones (384 to 412). |
| 430 | iPhone Pro Max and Plus models, the widest common phone. |
| 768 | Tablet portrait (iPad and most Android tablets), and the usual tablet breakpoint. |
| 1024 | Tablet landscape, and small laptops. Also where many frameworks switch to desktop layout. |
| 1280 | Common laptop width (1280x720 and 1366x768 both appear in the desktop top five). Also the WCAG 400% zoom baseline. |
| 1536 | 1536x864 is second on desktop: Windows laptops at 125% scaling. Catches max-width and line-length problems on large screens. |

Source: Statcounter Global Stats, screen resolution, October 2026
(`gs.statcounter.com/screen-resolution-stats/mobile/worldwide` and
`.../desktop/worldwide`). Top mobile: 414x896 at 12.7%, 360x800 at 8.6%,
384x832 at 7.2%, 390x844 at 5.3%, 393x873 at 4.4%, 360x780 at 3.3%. Top
desktop: 1920x1080 at 27.8%, 1536x864 at 9.1%, 1366x768 at 7.5%,
1280x720 at 4.4%. These are CSS pixel sizes as browsers report them. Share
shifts by audience and country, so check the project's own analytics when
it has them and swap in `--widths` accordingly.

Widths of 384 to 412 are not listed separately: layouts that work at 360
and 414 work between. 1920 is omitted because it adds cost without
revealing new problems once 1536 passes.

## Device settings the script applies

| Setting | Phones and tablets (up to 1100) | Desktop |
| --- | --- | --- |
| `isMobile` | true | false |
| `hasTouch` | true | false |
| Device scale factor | 2 | 1 |
| Viewport height | 740 (800 above 500 wide) | 800 |

`isMobile` makes Chromium honor the viewport meta tag the way a phone does.
With no meta, the layout width becomes 980px and the script prints a note.
A scale factor of 2 gives readable screenshots; budget Android phones run
between 1.75 and 3, and layout in CSS pixels does not change with it.

## What the script does not model

Real font metrics and fallback fonts, the on-screen keyboard, dynamic
browser toolbars that change viewport height, OS-level font scaling (test
by setting Android font size to the largest), slow CPUs and networks,
and landscape phone orientation (rerun with `--widths 640,740,800` for
landscape phones). Use the real-device step for these.

## Notes on the checks

- `OVERFLOW` compares `documentElement.scrollWidth` to the requested device
  width when the page sets `width=device-width`. Phone browsers widen
  `window.innerWidth` to fit overflowing content, so comparing against it
  would hide the problem.
- `WIDE` lists elements whose box extends more than 1px past either edge,
  skipping those clipped by a scrolling ancestor that sits within the
  viewport and children whose parent is already listed. Fixed-position
  elements are included.
- Viewport meta problems: missing meta, `user-scalable=no` or `0`,
  `maximum-scale` below 2, no `width`. Blocking zoom fails WCAG 1.4.4.
- `SMALLTEXT` uses the computed font size of visible text nodes after any
  CSS scaling; 12px is a floor for legibility on a phone, not a WCAG rule.
