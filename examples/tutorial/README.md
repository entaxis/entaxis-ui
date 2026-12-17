# Tutorial chapter integration

The [patch](component.patch) applies to a Git archive of
`entaxis/tutorial@8228cd133f7d1648acb6614101492634c59996da`. The tutorial
checkout supplies only that object. The archive, modified files and both
site trees live under `build/tutorial/`. No tutorial branch, submodule or
published site depends on this comparison.

## Build both editions

Run from the root of this repository on Linux x86-64 with Git, tar and patch.
Set `TUTORIAL` to an absolute path to a clone containing the pinned revision and
`LEGACY` to the unpacked [Entaxis 0.3.0 distribution](../../DEVELOPMENT.md).
`task releases` unpacks it to `build/releases/entaxis-0.3.0-x86_64-unknown-linux-gnu`.
Start with no `build/tutorial` directory so an earlier comparison stays intact.
Each edition gets a fresh copy of the archive. The production reads tutorial
content and records in addition to the packages it imports.

```sh
(
  set -eu
  pin=8228cd133f7d1648acb6614101492634c59996da
  mkdir -p build
  mkdir build/tutorial
  git -C "$TUTORIAL" archive "$pin" > build/tutorial/tutorial.tar
  for edition in baseline portable; do
    dir=build/tutorial/$edition
    mkdir "$dir"
    tar -xf build/tutorial/tutorial.tar -C "$dir"
    mv "$dir/site" "$dir/original"
  done
  patch -d build/tutorial/portable -p1 --batch --fuzz=0 < examples/tutorial/component.patch
  cp 0-spec/entaxis-ui.spec targets/web/entaxis-ui-web.spec build/tutorial/portable/spec/

  realize_tutorial() {
    set -- -w spec -w content -w runtime -w records -w deploy \
      -w "$LEGACY/systems/specs/pillars" -w "$LEGACY/systems/specs/std"
    for domain in agentic/agentic boundary-http consensus construction database \
      distributed governance http industry market messaging networks organization \
      patterns software-delivery software-engineering topology traffic web-formats; do
      set -- "$@" -w "$LEGACY/systems/specs/domains/$domain.spec"
    done
    "$LEGACY/bin/entaxis-realize" "$@" simulate --system tutorial/Production \
      --scenario publish --field files --as tree --out site
  }
  (cd build/tutorial/baseline && realize_tutorial)
  (cd build/tutorial/portable && realize_tutorial)
  diff -qr build/tutorial/baseline/original build/tutorial/baseline/site
  grep -q 'data-eui="chapter"' build/tutorial/portable/site/index.html
)
```

Open `build/tutorial/portable/site/index.html` to inspect the new card.
Choose `build/tutorial/baseline/site/index.html` for the published component
and original styles. Switching editions leaves the checkout unchanged.

## Reviewed comparison

[The reviewed run](../../records/tutorial/README.md) also ran each edition's original
checks, realized each site twice and verified its SHA-256 manifest. The baseline had to
match the committed site. The comparison checked the file map, every HTML anchor
destination and script tag, and all unchanged files. It reversed the card wrapper
change on a copy of the portable index for a byte comparison with the old HTML.
The tutorial's page about its own implementation includes new source excerpts.
Its text and the generated stylesheet are expected to change.

The [Entaxis browser driver](vendors/tutorial-browser.spec) used the Entaxis 0.6.2
CDP catalog and a local Chrome-family browser. It served the portable tree on
loopback and recorded 32 samples and four focused screenshots under
`build/tutorial/evidence/`. The tutorial's hard gates and screen-only journeys ran on
that same site. Those checks used Node and npm. The first run populated `UX_TOOL`
with Playwright 1.65.0 and axe-core 4.14.0 from the tutorial's package manifest
and installed the matching Chromium headless shell.

## Integration boundary

The tutorial still owns `ChapterCard`, composition, routes, `Doc` and
the HTML list. Its production builds the route table from the composed
chapter pages independently of the links in navigation. It refuses an
empty name, unresolved ID, different path or invalid projection before
writing drafts. The link's visible title supplies its accessible name.
A CSS pseudo-element makes the surrounding card clickable. Its siblings
retain the number, lead and reading time in source order. The browser
receives ordinary escaped HTML, with one additional CSS fragment in the
existing stylesheet. The skip link uses the logical start edge so its
offscreen position works in right-to-left layouts.
