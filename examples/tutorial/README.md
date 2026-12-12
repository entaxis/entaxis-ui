# Tutorial chapter pilot

The [patch](component.patch) applies to a Git archive of
`entaxis/tutorial@8228cd133f7d1648acb6614101492634c59996da`. The tutorial
checkout supplies only that object. The archive, modified files and both
site trees live under `build/pilot/`. No tutorial branch, submodule or
published site depends on this experiment.

## Reproduce

Run from the root of this repository on Linux x86-64. Set absolute paths
with Task variables if the defaults in [Tutorial.yml](../../Tutorial.yml)
differ on this machine.

- `TUTORIAL` is a local Git clone containing the pinned revision.
- `LEGACY` is the unpacked Entaxis 0.3.0 release required by the tutorial.
- `RELEASE` is the Entaxis 0.6.2 release including the CDP catalog.
- The live checks require a local Chrome-family browser. The original
  tutorial checks also require Node and npm. The first run populates
  `UX_TOOL` with Playwright 1.65.0 and axe-core 4.14.0 from the tutorial's
  package manifest and installs the matching Chromium headless shell.

```sh
slot --here task pilot:check
```

`pilot:compare` runs each edition's original `task check`, realizes each
site twice and verifies its SHA-256 manifest. The baseline must also
match the committed site. The comparison checks the file map, every
HTML anchor destination and script tag, and all unchanged files. It
reverses the card wrapper change on a copy of the portable
index for a byte comparison with the old HTML. The tutorial's page
about its own implementation includes new source excerpts. Its text
and the generated stylesheet are expected to change.

`pilot:browser` serves the portable tree on loopback. Its
[Entaxis driver](vendors/tutorial-browser.spec) records 32 samples and
four focused screenshots under `build/pilot/evidence/`.
`pilot:ux` runs the tutorial's existing hard gates and screen-only
journeys on the same portable site. See [the reviewed run](../../records/tutorial/README.md).

## Select a build or roll back

```sh
slot --here task pilot:build EDITION=portable
slot --here task pilot:build EDITION=baseline
```

Choose `build/pilot/portable/site/` to inspect the new card. Choose
`build/pilot/baseline/site/` for the published component and original
styles. Each selection rebuilds its own directory from the archive.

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
