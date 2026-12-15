# From JSX to a checked page

[Start with one file](../website/hello/index.spec). `entaxis-ui init hello` creates
`hello/index.spec`. Define `Index()` in package `app`. The compiler uses the first heading
as the document title and supplies the default theme. `entaxis-ui build hello` runs one
publication scenario. The page is readable from disk without a script or server.

## Who does what

- Entaxis Core parses and checks the ordinary [element vocabulary](../0-spec/entaxis-ui-jsx.spec)
  and component declarations. The authoring adapter reads the structured template via
  `decl("component:app/Index")` before drawing. [Component discovery](../0-spec/entaxis-ui-author.spec)
  uses the package's `members` list to find the other components.
- [Projection](../0-spec/entaxis-ui-author/project.spec) checks declarations and the allowed
  capabilities, expands calls, binds public fields and validates one [PageNode](../0-spec/entaxis-ui/page.spec)
  tree. Failure yields a code and path without a usable root.
- [The starter](../3-web/starter/entaxis-ui-starter.spec) uses
  [ui_document](../3-web/entaxis-ui-publication.spec) to combine kit and application
  declarations. Custom publishers import `entaxis-ui-publication` for `Document` and
  `ui_document`. The [document target](../2-web/entaxis-ui-document.spec) takes a checked
  page and produces HTML. The [style adapter](../targets/web/entaxis-ui-styles.spec)
  supplies `document_layout` through `entaxis-ui-styles`. Project-specific targets can
  supply named hosts.
- [The command](../main.go) selects the release and package closure and invokes
  `entaxis-systems` or `entaxis-realize`. The [file writer](../publish.go) stages output,
  adds public files from `assets/` and checks the previous output digest before replacing it.
  The sibling receipt is local bookkeeping. Deploy only the output directory.
- `info` lists the entry point and packages. `tree` prints a page as JSON. `render` prints
  its HTML. Each request is an independent build. `test` selects the named scenario.
  None of these commands invokes the repository's full suite.

The [website](../website/entaxis.ui.json) and [form](../examples/form/entaxis.ui.json)
declare their own systems. For a custom production, put `entaxis.ui.json` in the project
directory, name the system and optionally a scenario (default `publish`). It must expose
`files`, a map of paths to strings including `index.html`, and `trees`, a map of HTML
paths to projected pages. `flow` and `journey` select the system and scenario for
interactive analysis. Supply only trusted project code and public assets.

## Bind the same JSX to a screen

The [controls](../0-spec/entaxis-ui/controls.spec) declare semantics on the
existing page node. A new style cannot make ordinary text submit a form.
[Dialog, Choice and Option](../1-kit/entaxis-ui-kit/forms.spec) and
[Collection](../1-kit/entaxis-ui-kit/layout.spec) compose like the other kit elements.
The [Books source](../examples/books/books-app.spec) defines the JSX once.
`library_view()` associates public reads and commands with the element IDs.
For example, the form owns Save and the dialog owns Escape. A button can
share that dismissal operation. The owner system guards the operations.

[ui_screen](../0-spec/entaxis-ui-compose/screen.spec) checks the selected target's
controls and operations and returns the original root, a bound program and an index.
Every instance has an ID, ancestry, control kind, declaration and program location.
Choices within literal field, column and row action records retain their owner's
operand. Their paths include the property and stable item name. Names must be unique.
The full [jsx_surface](../0-spec/entaxis-ui-compose.spec) profile remains available
for hosts with computed operands and multiple views.

[finite_screen](../0-spec/entaxis-ui-compose/playback.spec) accepts only direct
`display` and `intent` bindings from the supported subset. Read a string field,
optionally map it to a caption, or bind an operation with constant arguments and
one declared selection. A dialog reads the presence of its selected item. Use
only public synthetic data. See [the comparison](interactions.md#one-screen-on-web-and-headless)
for the bounds and the evidence collected by each target.

## Authoring limits

Use Column, Row, Grid, Text and local Link elements. IDs are stable and unique within
the expanded document. `If` takes a boolean field. `Each` takes a list and one child
with a stable key. The key must be unique within the list. The repeated subtree gets a
length-prefixed identity. Use a keyed Column around kit components in a list.

The page profile accepts literals, field paths and text interpolation. Compute expressions
and decisions in typed Entaxis functions before passing the snapshot. No arbitrary function
calls in page bindings, component-local state or event dispatch are implemented by this
profile. Host template values have mixed shapes. The adapter checks these dynamically and
uses typed records at the page boundary. Core reports ES311 warnings for those dynamic values.
Only active branches bind data or resolve supplied Include subtrees. Static template checks
also visit inactive branches.

For `<Include name="editor" />`, pass the editor's complete `jsx_project` result to
the parent target as `checked_includes: {editor: editor}`. The [composition example](../fixtures/composition.spec)
shows that the frame and the included controls keep their original qualified declarations.
The result must have succeeded and name one loaded component for each node. A missing
or extra owner fails at the inclusion path. You can still supply an unowned
`PageNode` through `includes`. Give each selected name to only one of the two maps.
Pass the original projection. The check verifies coverage and declaration resolution
and trusts the producer's attribution.

To share one checked subtree across rows, put the key on the parent and use an
unkeyed `Include` inside it. Each copy inherits the row key. The nested keys, IDs
and declaration links match a direct component call, even after reordering.
See [Shelves](../fixtures/composition.spec) for both forms.

```jsx
<Each of={ids} as="shelf">
  <Column id="shelf" key={shelf}>
    <Include name="editors" />
  </Column>
</Each>
```

For a separate prebuilt subtree per row, use a keyed `Include` directly inside
`Each`. Its key, name and root ID must agree. That form preserves the supplied IDs
for both checked and raw subtrees.

For a successful projection, `jsx_sources(values(result.definitions))` resolves each
qualified owner once. The result gives the declaration's original file, part number,
line, column and byte range `[start, end)`. Part zero denotes the package root. Other
parts follow Core's `spec_source(...).parts` order, starting at one. An unresolved
owner has no entry. Keep local file names private when exporting links.

The one-page target accepts local fragment links and `index.html`. The application-specific
targets own wider navigation and host capabilities. The [chapter adapter](../fixtures/entaxis-ui-chapter-jsx.spec)
retains field references in a UiDefinition before projection. Its [parity tests](../fixtures/author-chapter.spec)
compare it with the original typed link. This is a separate profile from the document renderer.

## Components and themes

The [kit](../1-kit/entaxis-ui-kit.spec) provides Heading, Subheading, Paragraph, Badge, TextLink,
LinkButton, InfoCard and Code. Put text between the opening and closing tags. For example,

```jsx
<Code id="command" filename="Terminal" language="Shell">entaxis-ui test hello</Code>
```

The [web component](../2-web/entaxis-ui-code-web.spec) labels the listing and emits
escaped, colored spans during the build. The host passes the body as `children: html`.
Text components accept one run containing literals and field references.
It binds the text once in the caller's scope and rejects nested markup in a text body.
Pass source code that contains markup as a string through a field, for example `{source}`.

The [layout kit](../1-kit/entaxis-ui-kit/layout.spec) accepts nested elements.
Use Stack for a column, Inline for a wrapping row, Tiles for a responsive grid and
Card for a surface with the active theme. Tabs takes labelled Tab children.
Each label selects a panel with native radio controls. IDs, labels and panel
contents are checked before the [web target](../2-web/entaxis-ui-document/tabs.spec)
renders a group. Arrow keys move the selection. Static pages need no browser script.

For a custom container, put one `{children}` in a Column, Row or Grid. These layouts
can nest. Siblings use the wrapper's arguments. The inserted elements stay in source
order and retain the caller's fields and instance keys.

```jsx
/// A panel with user-supplied content.
component Panel(id: String, title: String, children: html) {
    <Column id={id} role="group" variant="kit-card">
      <Column id="body">
        <Text id="heading">{title}</Text>
        {children}
      </Column>
    </Column>
}
```

A root `If` may guard this layout. The compiler checks both branches and evaluates
the caller's elements only on the allowed branch. The insertion point cannot be
inside a loop. A structural body cannot also supply text or a condition.
See [BooksFrame and FramedBooks](../fixtures/composition.spec) for a shared frame
around a page with actions and a collection.

The [form kit](../1-kit/entaxis-ui-kit/forms.spec) includes Form, TextField, Checkbox,
SubmitButton, ActionButton and AccessNotice. Put the field label in `label` and the
instructions between the TextField tags. The renderer reserves `<id>-hint` to connect them.
The [profile example](../examples/form/entaxis-ui-form-site.spec) supplies a host for
the disabled controls. Access selects the nested elements or a denial notice with
the same ID. It accepts a boolean from the public snapshot or a literal such as
`allowed={false}`. Never include private data in a static build. A service still
checks permissions on each request.

Every component uses explicit IDs, including the title and text within a card. Define
local components alongside `Index()` and call them directly, as in `<Welcome name="world" />`.
Advanced targets can select components and capabilities explicitly with `jsx_project`.

The default theme is `kit_theme()`. To change it, add [theme.spec](../website/hello/theme.spec)
to your project. Its `page_theme()` can start from either `kit_theme()` or `kit_dark_theme()`
and change individual fields with `put`. A custom KitTheme supplies background, surface,
ink, accent and on_accent RGB triples plus space and radius from 0 to 64. The existing engine checks
foreground contrast. The [stylesheet emitter](../targets/web/entaxis-ui-kit-web.spec) returns
no CSS on invalid tokens or failed contrast. Use [the fixtures](../fixtures/kit.spec)
for examples of both cases.

## What the examples prove

- The [tutorial](pages.md) uses JSX for the common document and both page layouts. Typed
  subtrees provide the article, navigation, grids and footer. The publication scenario
  built from JSX passed independently of the full world test.
- The [site](../website/entaxis-ui-landing.spec) publishes seven pages, including the
  [component library](../website/entaxis-ui-gallery.spec) and [playground](../website/runtime/README.md).
  The [browser checks](../website/review.mjs) cover 17 widths, enlarged text on narrow screens,
  keyboard and touch interaction, five projects and their three output modes, and automated
  accessibility scans in two color schemes. The editor uses the same Entaxis starter as the CLI.
  The tests compare the initial HTML and page tree with a freshly built project.
  [Grid hill climb](../website/entaxis-ui-climb.spec) requests one model transition per step.
  The other five pages and the gallery theme switch work with scripting disabled.
- The [profile editor](../examples/form/README.md) connects a contract to a redacted
  snapshot, a local HTTP service and signed test decisions. Simulation, generated scenarios
  and random walks operate on the Entaxis system.
- The [grid model](../0-spec/entaxis-ui-fitting.spec) minimizes total rows for the four tutorial
  groups over 320 to 1440 logical pixels. It exempts a single column from the minimum card width.
  Entaxis searches 42 pairs of breakpoints. The release lacks a native climb option, so a
  bounded Entaxis scenario also tries neighboring breakpoints and keeps strictly better
  feasible moves. With a minimum card width of 320 both searches reach 736 and 1088.
  The climb lowers the score from 11790 to 10766 in four moves. The [CLI tests](../ui-results.spec)
  check wider cards and infeasibility too. These results concern this layout and cost model.
  The tool does not rewrite a layout automatically.

## Theme search

A [design brief](../1-kit/entaxis-ui-appearance.spec) supplies an identity,
product settings and one to three task profiles. Start with the [Books
fixture](../fixtures/books.spec). The first profile supplies the current
theme. Other profiles and approved recipes supply the alternatives.

The kit reads search coordinates from the
[ThemeSearch model](../1-kit/entaxis-ui-appearance/search.spec). It checks
four rhythms, three changes to the accent and two choices of frame per
profile. The first rhythm intentionally exercises a refusal. Each trial
checks a pair of bright and dark themes. The pair keeps the same geometry
across modes. `theme_score(pair)` is the minimum of 13 foreground and
background contrast ratios in each mode. The normal floor is 4.5.

- `theme_trials(brief, 16, 4.5)` retains decisions and rejection reasons.
  A structurally valid brief can be explored even when a seed fails.
- `theme_offers(brief, 16, 4.5)` keeps one valid proposal per design.
  `theme_candidates` returns the designs and `theme_recipes` gives their
  coordinates in the same order. Keep reviewed recipes under stable IDs.
- [`theme_collection(brief, choices, 12, 16, 4.5)`](../1-kit/entaxis-ui-appearance/selection.spec)
  returns `current` and exactly 12 `alternatives` on success. With three
  profiles, supply ten approved choices. A nonempty `code` means the entire
  publication was refused. The stricter bounds supplied to this function
  apply to every alternative. The current theme must pass the base checks.
- Persist a `ThemePreference` such as `{family:"desk", mode:"sys"}`.
  `theme_resolve(collection, preference, systemDark)` returns a concrete
  token key for the device. It returns an empty key for an unknown family
  or a refused collection. Explicit `bright` and `dark` ignore device changes.

Run the fixture and the bounded model from the SDK checkout.

```sh
entaxis-systems --no-stdlib -w 0-spec -w 1-kit -w fixtures/books.spec --closure books test --full
entaxis-systems --no-stdlib -w 0-spec -w 1-kit --closure entaxis-ui-appearance check-model entaxis-ui-appearance/ThemeSearch --no-reduce
```

The application decides which designs to keep and where to save them.
The renderer applies the resolved tokens. Actual text, clipping, focus and
device appearance changes still need review on the target.
