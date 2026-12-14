# Entaxis UI

The [roadmap](roadmap.spec) tracks Entaxis UI, Entaxis Web and UI Studio in this repository.
The [implementation notes](records/roadmap.md) describe the checks available today.

Write a page in Entaxis JSX, bind public data and compile it to static HTML. Inspect the same
page as a typed tree. The [tutorial](examples/pages/index.spec) uses that tree for its website
and a [Qt 6 reader](targets/linux/README.md).

[CLI reference](CLI.txt) · [Start with an example](website/hello/index.spec) · [Component kit](1-kit/entaxis-ui-kit.spec) · [Forms and access control](examples/form/README.md) · [Website source](website/entaxis-ui-landing.spec)

## Where the code lives

- [Entaxis UI](0-spec/) defines the portable tree and JSX. The [kit](1-kit/) supplies components and themes.
- [Headless](2-headless/) and [web](2-web/) each read that tree. [Entaxis Web](3-web/) assembles a site.
- [UI Studio](studio/) discovers suites, measures components, searches variants and renders the inspector.

[Run the starter directly with Entaxis](DEVELOPMENT.md#run-the-projects-with-entaxis) or use the existing CLI below.
The [migration plan](roadmap.spec) tracks the remaining Go host and [platform adapters](targets/).

## Try an interactive page

[Books](fixtures/books-app.spec) has one JSX layout and one system. Edit a book,
change its status and choose Save or Cancel. The Web target uses a native dialog.
Headless replays the same model without a browser. The example runs offline and
resets on reload. [Build it from source](DEVELOPMENT.md#build-books-from-source)
and see [how the comparison works](records/interactions.md#one-screen-on-web-and-headless).

## Build a page

Download the Linux x86-64 archive and `SHA256SUMS` from the
[private v0.2.0 release](https://github.com/entaxis/entaxis-ui/releases/tag/v0.2.0).
It includes the Entaxis 0.7.0 engines, the UI command, Studio and the SDK sources.

```sh
sha256sum --check SHA256SUMS
tar -xzf entaxis-ui-v0.2.0-linux-x86_64.tar.gz
cd entaxis-ui-v0.2.0-linux-x86_64
export ENTAXIS_HOME="$PWD"
export PATH="$ENTAXIS_HOME/bin:$PATH"
```

Open `demo/books/index.html` to edit the sample books offline. Open
`demo/site/components.html` to browse the component library alongside the JSX.
Both pages are included in the archive. To rebuild Books, use the
[build instructions](DEVELOPMENT.md#build-books-from-source) from this directory.

From the Entaxis UI bundle, run `bin/entaxis-ui` directly or use the command on PATH.
The [native Linux build](DEVELOPMENT.md#build-the-native-linux-command) keeps the compiled
`entaxis-ui-host` beside the launcher. Install the entire bundle together.
The CLI uses the same three catalog packages for builds, tests and Studio.
These are `html`, `information` and `logic`. It loads them from the selected release.
Use `entaxis-ui info` to see which packages your project uses.
The CLI disables automatic imports from the rest of the system catalog.
`VERSION` and `REVISION` identify this UI release. The bundled `release.json`
describes the upstream Entaxis toolchain. The UI archive contains only the
engines and catalog files needed for the starter, Studio and Books.

The [optional HTTP writer](records/review.md#direct-browser-http) uses `browser-app`
from the full Entaxis 0.7.0 catalog. The [browser checks](records/interactions.md)
run from source with the development tools listed in [Development](DEVELOPMENT.md).

```sh
entaxis-ui init hello
entaxis-ui build hello
```

Open `build/site/index.html`. Edit the greeting in `hello/index.spec` and rebuild.
The compiler starts with `Index()` and finds the other components in package `app`.
For a custom theme, add [theme.spec](website/hello/theme.spec) beside `index.spec`.
Use another output directory for another project. The tool refuses to replace an unknown
directory or overwrite changes to generated files.

```sh
entaxis-ui info hello
entaxis-ui test hello
entaxis-ui tree hello
entaxis-ui render hello
```

For an interpreted development build, use Go 1.23 or newer. Point `ENTAXIS_HOME` at the
unpacked [Entaxis 0.7.0 release](https://github.com/entaxis/entaxis/releases/tag/v0.7.0%2Bzigcore.0b0651e7.zigrealize.afc57a4c.systems.06aeef67).
Alternatively, put the release's `bin` on PATH. The Go adapter has no third-party dependencies.

```sh
go build -trimpath -o build/entaxis-ui .
export PATH="$PWD/build:$PATH"
entaxis-ui build website --out build/guide
entaxis-ui tree website --page guide.html
```

Open `build/guide/index.html`. The logo takes you back to the overview.

- **Get started** walks through a first page, a local component and a custom theme.
- **Reference** covers the [component library](website/entaxis-ui-gallery.spec),
  data, access checks, layout and commands. Compare 25 components in both themes.
- **Playground** opens five editable projects. Change `index.spec` or `theme.spec`
  and choose **Run** to inspect the preview, HTML and page tree. **Save file** downloads
  the active file. Save each changed file before leaving the page.

Open **Grid hill climb** from Playground or Reference. **Run** starts the search.
**Pause** holds the current trial. **Step** asks Entaxis for one trial or decision.
Change the minimum card width or gap to try a different constraint.

All seven pages open from disk. [Playground and Grid hill climb](website/runtime/README.md)
use the local WebAssembly interpreter. Generated starter pages have no scripts.

## Compose a page

Use [layout components](1-kit/entaxis-ui-kit/layout.spec) to group other components.
The browser handles tab selection with native controls. Try this as `index.spec`.

```jsx
/// A notebook with two panels.
package app;
use entaxis-ui-kit;

/// Switch between draft and sent notes.
component Index() {
    <Tabs id="book" label="Notebook">
      <Tab id="drafts" label="Drafts">
        <Paragraph id="note">Finish the map.</Paragraph>
      </Tab>
      <Tab id="sent" label="Sent">
        <Badge id="status">Delivered</Badge>
      </Tab>
    </Tabs>
}
```

[Form controls](1-kit/entaxis-ui-kit/forms.spec) start disabled. The
[profile editor](examples/form/entaxis-ui-form-site.spec) connects them to a signed
test workflow. `Access` chooses what to render from a public decision.
The service authorizes every read and write.

## Verify behavior

The [form](examples/form/) declares an editing contract, a stored revision and two callers
with different responsibilities. A separate service approves or rejects each pending change.
The example models that service with signed test decisions.

```sh
entaxis-ui simulate examples/form --scenario save
entaxis-ui derive examples/form
entaxis-ui random-walk examples/form --walks 100
```

### Develop with a live preview

```sh
cd examples/form
entaxis-ui dev --ui
```

Open an app at mobile, tablet or desktop width. Save a change to an existing
`.spec` file. A successful build refreshes the page and resets stale test results.
If a build fails, the last working page stays visible alongside the error.
Restart after changing the project configuration or external assets.
**Explore states** checks progressively deeper bounds, then runs the requested
random walks. The runner shows the selected scenario’s own measures.

**Components** lists declarations and their uses. **Declared scenarios** runs the selected
system. With a [browser review](records/interactions.md), **Scenarios** runs one
derived witness, all matching cases or every state and command pair in Core.
Refusals include the rejecting guard and a replayable trace. Browser writes stay
in the isolated review. Pending change sets remain visible.

**Measurements** opens the site, page, viewport and component tree. **Check all**
evaluates the recorded samples or renders inert copies of local pages. Pick any
component to try a threshold on itself or its subtree. **Random walk** follows a
repeatable sequence of measured page and viewport changes. **Compare layouts**
checks a larger control size against the same samples. The clean build KPI times
a fresh publication at dev startup. Lower is better.

For a local HTML directory, [automatic exploration](records/exploration.md)
discovers pages, runs keyboard interactions at four viewport sizes and
checks the activated components. Studio lists the steps, failures and
unsupported controls under each measured page and viewport.

**KPI history** records a baseline on the first complete check. Select a page,
viewport or component to compare it over time. Choose a metric and a baseline
to see the change. The records stay with the project through a restart.
[Read the comparison rules](records/interactions.md#kpi-history) or
[define application measurements and rules](records/interactions.md#component-measurements).

**Evolve UI** measures a locally rendered publication without configuration. For example, run
`entaxis-ui dev website --ui` from this repository. It checks every published
page at three widths and tries spacing changes for all components
in the same passes. **Component KPIs** shows each page-local ID, its
vertical footprint and the change at each width. Filter the results or open
a comparison without running another search. The website ships its accepted
layout. See the [paired website results](records/website-study.md) for what
changed and how to repeat the comparison.

**Review changes** pairs screenshots and KPIs at the same viewport for
the selected page or component. **Preview change** keeps the files untouched.
**Discard** closes the proposal. **Accept** saves the combined
proposal in `entaxis.ui.css`, which build and render include automatically.
**Undo** restores the previous file while the session and source still match.
The [form publisher](examples/form/entaxis-ui-form-site.spec) also offers
**Optimize compact** for a named objective that edits its parameter defaults.
See [how the scores work](records/scenarios.md#tunable-layouts-and-components).

The local process is `entaxis-systems serve`. It chooses a free loopback port.
Use `--port N` to fix the port, `--no-open` to print the link, and Ctrl+C to stop.
Use trusted projects on a private workstation. The local API serves source files.

### Run scenarios offline

The private Linux bundle includes `bin/entaxis` as a second name for the UI tool.
Add its `bin` directory to PATH or run the same command with `entaxis-ui`.

```sh
entaxis-ui test examples/form --ui
```

Choose **Run all**, select **retry**, then step through its two submissions.
The first decision leaves the original handle in place. The second updates it.
The final measures show two completed edits. **Run** starts the selected scenario
from its own initial state. Previous and Next inspect its recorded trace.

The offline [runner](studio/web/entaxis-ui-runner.spec) opens from the local cache.
`--no-open` prints its path. Use `--system package/System` and `--scenario name`
to select a different system or starting scenario. The page loads the interpreter and
the system's sources on the first run. Keep this folder private. Run the command
again after editing the project. Application builds omit the runner.

Runner load and trace render times describe the tool itself. Expand **Page preview**
when a scenario produces HTML to measure the static page separately. Simulation
time measures a local interpreter call. The [runner notes](records/scenarios.md)
explain measurement limits and the browser experiment.

The [grid experiment](0-spec/entaxis-ui-fitting.spec) compares a full search of the tutorial's
breakpoint choices with a bounded hill climb. Both commands report candidates. Neither edits
the project's layout.

```sh
entaxis-ui optimize --param min_card=320
entaxis-ui hill-climb --param min_card=320
```

For diagrams, [graph layout](records/graph-layout.md) fits a labelled grid to
the width available inside its frame. It keeps the original node and text
sizes. Use `graph_fit` at render time and `GraphSearch` to check the choice
against all 348 candidates with Core.

## Implementation and evidence

- [Authoring and compiler contract](records/authoring.md) · [Design](entaxis-ui.md)
- [Tutorial and Linux comparison](records/pages.md) · [Interactive lending](examples/library/README.md)
- [Conformance and limits](records/review.md) · [Migration](records/migration.md) · [Development checks](DEVELOPMENT.md)
