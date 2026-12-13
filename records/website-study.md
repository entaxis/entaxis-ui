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

## Live comparison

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

## Reproduction

Run `entaxis-ui dev website --ui` to inspect the shipped layout. In a separate
copy of `website` without `entaxis.ui.css`, use **Evolve UI** and **Accept**
to reproduce the search. Use `entaxis-ui build website` to include the saved
stylesheet. The website review checks the built pages with Playwright and
axe-core in the repository's browser tests. The shipped pages require neither.
