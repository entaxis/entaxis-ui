# Website layout comparison

The published site uses [the measured stylesheet](../website/entaxis.ui.css).
The goal was to reduce scrolling without shrinking controls, hiding content
or moving an action farther below the fold. A shorter page alone cannot
establish that a person finishes a task faster.

## Selection

We used **Evolve UI** on all seven routes before applying any override.
The [Entaxis model](../studio/analysis/entaxis-ui-evolve.spec) supplied six shared
spacing choices including the original. The browser measured 402 page-local
IDs. Of these, 295 had a visible box and 140 had adjustable spacing.
The other 107 IDs include inactive panels and controls created or revealed
by scripts. The search compared 390 × 844, 768 × 1024 and 1280 × 800.

The first candidate reduced the heights of four links from 52 to 48 px.
They still cleared the minimum size check. A second run protected the
original control dimensions and scroll distance to every measured action.
It adjusted 109 components directly and reduced 121 footprints in the
combined layout. Repeating the search found no further gain in this space.
Shared passes couple parents and children, so individual deltas cannot
be added together or attributed to a single edit.

## Original comparison

The [browser comparison](../website/campaign.mjs) measures the same loaded
DOM with the final stylesheet disabled and enabled. Scripts run, fonts load
and the playground and grid reach their ready states. We checked light and
dark modes at the three search sizes and six additional sizes. The latter
are 320 × 568, 568 × 320, 704 × 900, 705 × 900, 1024 × 768 and 1440 × 900.
The two adjacent widths cover the navigation breakpoint.

Each pair must retain the same visible controls, with no smaller dimensions,
no extra scroll to reach any of them, no horizontal overflow, no increase
in offscreen controls and no additional page scroll. The file names one
action per page for reporting scroll to its bottom edge, including Run in
the playground and Run on the grid. The normal website suite separately
checks actual navigation, editing, search, keyboard and touch interactions
and accessibility. Its browser report contains the individual pairs under
`layoutPairs`.

### Recorded observations in Brave

The median reduction in scrollable page height was 92 CSS px over 126
pairs. The reduction ranged from 16 to 236 px. For the 84 pairs at sizes
outside the search, the median reduction was 96 px. Every pair had less
scrollable height. The four links retained their 52 px height. Six disabled controls in the
component gallery also retained their sizes.

| Page | Median scroll reduction in CSS px |
| --- | ---: |
| Overview | 92 |
| Get started | 100 |
| Reference | 226 |
| Components | 188 |
| Playground | 23 |
| Grid search | 16 |
| Source | 36 |

The unprotected candidate saved 302 more CSS px in total over these 126
comparisons. We chose the larger controls. That is a design trade-off.
Theme and viewport combinations are repeated measurements of these pages.
They do not represent independent users. No page load, completion time or
conversion improvement is claimed. The additional stylesheet costs 21,122
bytes before compression.

## Incremental docs change

Starting from `217616d`, **Verify change** could not replay an affected
installation link on Get started at any of the four verification widths.
**Retry without edits** left that page alone. The verified stylesheet adds
571 bytes. The browser reran all seven pages at 320, 390, 768 and 1280 px.
The 126 derived keyboard checks passed on each side. That run listed 60
unsupported occurrences across the 28 samples. The saved build matched
the verified candidate, and Undo restored the previous stylesheet.

The [layout comparison](../website/campaign.mjs) now also loads the rules
preceding the last saved block. This distinguishes the latest edit from the
cumulative change. In Chromium, each of the nine sizes in both themes saved
24 CSS px of scrolling on Components and 4 on Reference. The other five pages
had zero change. These measurements cover the same DOM in three stylesheet
states. The separate keyboard run builds both publications from source.

## Keyboard coverage

The 60 gaps at `0fb0e90` were 15 controls at four widths. The
[local action checks](exploration.md#local-actions) cover six controls
on the hill climbing page, seven on Playground and two theme choices in
Components. Before the product links, the four widths had 50, 50, 43 and 43 checks.
Each page must have a successful witness for each authored action and
enabled native field at each width. Ordinary outbound links, including
the installation link, remain outside this activation inventory.

## Building apps and improving layouts

The [overview](https://entaxis.github.io/entaxis-ui/#products) adds five links
to sections on UI, Kit, Web, Studio and the SDK. Studio derived five more
keyboard checks per width. The revised site passed 55 at 320 px, 55 at 390 px,
48 at 768 px and 48 at 1280 px. All 206 ran with no unsupported actions.

The [Chromium comparison](../website/campaign.mjs) on the revised pages
measured a median reduction of 92 CSS px across 126 pairs, including a median
of 96 CSS px across the 84 held-out pairs. On the overview alone, the
reduction ranged from 44 to 102 CSS px across 18 pairs. Each pair compares
the same content with the measured spacing disabled and enabled. These
numbers isolate the effect of spacing on the new pages. They do not compare
the lengths of the old and new copy.

## Studio layout

The [Web driver](../targets/web/web-driver.mjs) measures a named spacing
property on a ready screen. It restores the original style, viewport and
document scroll position. [Layout search](../studio/analysis/entaxis-ui-layout-search.spec)
pairs each component with the same key, parent, tag and control status at
that size. It checks observed width including the scrollbar gutter and
counts scroll in the page and its nested regions. A missing control, a
smaller target, a harder reach or a local invariant failure vetoes the
trial. The [Core search](../studio/analysis/entaxis-ui-spacing.spec) and
neighbor climb receive the same samples.

For Studio, both searches chose a 12 px reduction on each of four screens
from the ordered trials 0, 4, 8 and 12. The three selection sizes match
the docs study. The six other sizes plus 375 × 844 check the chosen setting
without fitting again. The browser report stores these sums in
`studioLayouts`. Both sides use the revised layout with only `--studio-trim`
varied. This isolates the spacing change from the other layout edits.

| Screen | Scroll at 0 px across seven held-out sizes | Scroll at 12 px |
| --- | ---: | ---: |
| Preview | 12,486 | 11,955 |
| Components | 20,632 | 20,436 |
| Measurements | 8,418 | 8,184 |
| Proposal | 31,401 | 30,567 |

Separately, comparing the Studio shell at `217616d` with the revised shell
on identical docs, the visible preview grew from 313 to 422 px at 390 × 844
and from 400 to 488 px at 1280 × 800. The suite checks **Get started** inside
the frame against both viewport edges. It fits on arrival at all eight test
sizes at least 768 px tall. The two shorter screens still require scrolling.
The last result in both scrollable lists must be reachable by keyboard on
mobile and desktop.

## Reproduction

Run `entaxis-ui dev website --ui` to inspect the shipped layout. In a separate
copy of `website` without `entaxis.ui.css`, use **Evolve UI** and **Accept**
to reproduce the original search. To repeat the incremental run, start with
the stylesheet at `217616d` and follow the [verification steps](exploration.md).
Use `entaxis-ui build website` to include the saved stylesheet. The website
review checks the built pages with Playwright and axe-core. Pages runs the
Studio interactions and both layout comparisons before deployment. The
shipped pages require neither browser testing dependency.
