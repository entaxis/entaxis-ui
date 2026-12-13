# Page portability on Linux

The [tutorial revision](https://github.com/entaxis/tutorial/tree/62f684aad1b2c7af6b49b6d3d103f7353752e14d)
defines the overview and chapter pages in [Entaxis](https://github.com/entaxis/tutorial/blob/62f684aad1b2c7af6b49b6d3d103f7353752e14d/spec/tutorial/page.spec).
The production renders the site from one edition. It can also serialize that edition as the
input for another target. No HTML or CSS is parsed to construct the Linux view.

## The production system

[`tutorial/Production`](https://github.com/entaxis/tutorial/blob/62f684aad1b2c7af6b49b6d3d103f7353752e14d/spec/tutorial.spec#L38-L78)
names the package and system. Its [publish scenario](https://github.com/entaxis/tutorial/blob/62f684aad1b2c7af6b49b6d3d103f7353752e14d/spec/tutorial.spec#L279-L303)
gathers the book, parses Markdown, composes the pages, renders drafts, inspects them and
publishes the accepted files into system state. The last step refuses unresolved findings.
The realization command writes `files` as a directory or `edition` as JSON on disk.
No remote deployment occurs.

The private [patch](../examples/pages/tutorial.patch) replaces the page constructors
in an archive with [JSX](../examples/pages/index.spec). The introductory section,
part order, navigation columns and reading order are defined before either target draws.
The public PR retains the typed functions. At the pinned revision all 23 website files and
the page export match byte for byte. The web build runs one scenario. The comparison also
exports twice to check determinism.

The tutorial fixture includes an interpreter for the interactive exercise.
[The runner](https://github.com/entaxis/tutorial/blob/62f684aad1b2c7af6b49b6d3d103f7353752e14d/spec/runner.spec#L1-L8)
loads it and the library example on demand. The homepage, page layout and stylesheet
are already rendered. A separate repository test can select every package in the world.
Use `entaxis-systems test --system tutorial/Production --scenario publish` to check just this workflow.

## Reproduce the change

Run `slot --here --timeout 30m task pages:check` with the dependencies in the [development notes](../DEVELOPMENT.md).
The [comparison](../Pages.yml) exports the book twice, compares the committed site, and runs an
independent build whose only edit is to the wide tile frame in the Entaxis source of a scratch
copy. The checked public source and both renderers stay unchanged.

| Input | Chromium at 1280 | Qt Widgets at 1280 |
| --- | --- | --- |
| Published layout | 3 columns, gap 16 | 3 columns, gap 16 |
| Changed frame | 2 columns, gap 24 | 2 columns, gap 24 |

The comparison measures the second part's three cards. Both runs use the same compiled Linux
reader. The browser and native screenshots are `proof/browser.png` and `proof/overview.png`
under `build/pages/book` and `build/pages/probe`.

The SHA-256 of the reviewed page export is
`d206c3bb1b85195875688fc7c731b10b062456c0c3c5a1dc9472b25600e13f24`.
The alternative export has SHA-256
`16f4b968d8a51f2805de3cf1b9b0a09c8955497f211ab97a128c47fe5896b71b`.

## Observations

- Each export produced 30 native observations across 15 pages at widths 375 and 1280.
  Entaxis checked the widget order, visibility, node kinds, roles, routes and layout names.
  All 14 card controls opened their destinations. The state-space chapter displayed three graphs.
- A separate Chromium review compared [the preceding card build](https://github.com/entaxis/tutorial/tree/24fe7779e731e572d966ca95d94fa0c7d85fae6b)
  and the new site. The projected regions and navigation agreed across 15 pages.
  Widths 375, 864, 865, 1023, 1024, 1216, 1217 and 1280 covered the responsive transitions.
  Eight light and dark screenshots of the overview and the first-system chapter matched the
  preceding build byte for byte. Keyboard checks covered both menu and sidebar journeys.
  At 200% root text, the former zero-width reading column at 1280 was 632 pixels wide.
- This is evidence for the [page profile](../targets/linux/README.md). Browser search, reading
  controls and formatted content are host capabilities. The Linux reader uses title search and
  recorded exercise results. SwiftUI execution, manual assistive technology checks and a
  general interactive renderer remain separate work.
