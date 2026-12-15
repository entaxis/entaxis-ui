# Private tutorial comparison

Reviewed on 2026-12-12. [Run it locally](../../examples/tutorial/README.md).
The [matrix](matrix.json) identifies the source, both site manifests,
browser, driver, locale, font environment and focused screenshots.
The evidence covers the pinned tutorial on Linux.

The [original run](https://github.com/entaxis/entaxis-ui/blob/40b297af613947f0ae2987ca4229b29230d8bab4/records/tutorial/matrix.json)
keeps the recorded inputs for the measurements below. On 13 December 2026 both site
trees matched that run byte for byte after the tutorial build and driver were renamed.
The source digests in the local matrix identify the current reproduction inputs.
The [browser driver](../../Tutorial.yml) now uses the shared Entaxis 0.7.3 release.
The matrix keeps the driver version and timings from the original observations.
Both tutorial editions still build with 0.3.0.

## Production

Entaxis 0.3.0 realized both editions twice. Each edition reproduced
its own SHA-256 file manifest. The baseline also matched the committed
site on the tutorial revision. All 23 paths, every anchor destination,
script tag and JavaScript file were preserved.

- Baseline produced 9,619,508 bytes in 1,593 ms and passed 1,817 scenarios.
- Portable produced 9,622,160 bytes in 1,068 ms and passed 1,829 scenarios.
- Both passed all three realization checks. Timings are single first
  build wall times on a shared host.

The 2,652-byte difference covers the index, two live source excerpts in
`how-this-site-is-made.html` and the stylesheet. CSS grew from 47,823 to
48,871 bytes, including the logical positioning of the skip link.
Removing the new wrapper and moving the anchor back around the four
existing spans restored a byte-identical index.

C03 covers unresolved chapters and a page whose composed path disagrees
with navigation. A separate refusal covers a whitespace-only name.
Each failed before any draft or published file existed.

## Browser

The Entaxis CDP adapter passed all 32 live samples. The main 24 combine
320, 768 and 1280 CSS pixels with 100% and 200% root text, LTR and RTL,
and light and dark themes. Two more cover 375 pixels. Six cover separate
miniature books in both themes. Four local driver scenarios also passed.

- C01 verified one named chapter link with four ordered text runs.
- C02 round-tripped markup, quotes and an ampersand in text and the
  accessible name. The title contained only a text node.
- L05 and A01 retained the full Arabic and unbroken titles at 320 pixels
  and 200% text. Neither extended past the card. The smallest measured
  contrast across all 128 text runs was 6.34 to 1.
- A02 followed all 14 chapter links by Tab. Enter reached
  `what-is-entaxis.html` with the expected heading at both screenshot
  widths in both themes. The focused title had a solid 2px outline.
  Clicking 12px inside the upper corner also reached the first chapter.

The tutorial's Playwright 1.65.0 checks used Chromium 158.0.8127.18,
axe-core 4.14.0 and Node 22.23.3. The 150 original page samples had
zero hard gate failures, axe violation nodes or hidden focus indicators.
The screen-only harness completed all 48 journeys.

One historical measure differs from the tutorial's R-06 record. At
390 × 844 in light mode, 66 code blocks scrolled internally. R-06
recorded 65. Applying the same width check to both pinned editions
gave equal counts for every page, including three blocks on the
unchanged `developer-tools.html` page where R-06 counted two.

These are automated observations. Human keyboard review, assistive
technology announcements and manual browser zoom remain unverified.
The baseline selection stays available.
