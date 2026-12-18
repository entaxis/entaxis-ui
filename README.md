# Entaxis UI

[Documentation](https://entaxis.github.io/entaxis-ui/) · [Get started](https://entaxis.github.io/entaxis-ui/guide.html) · [Component gallery](https://entaxis.github.io/entaxis-ui/components.html) · [Playground](https://entaxis.github.io/entaxis-ui/playground.html) · [Try it](https://entaxis.github.io/entaxis-ui/try.html)

Build a working app in Entaxis JSX. Describe the screens, actions and rules once.
Studio derives interactions from the model, measures the rendered controls and
searches for layouts that reduce scrolling. Review the screenshots and measurements
before accepting a change.

[Watch a layout evolve](https://entaxis.github.io/entaxis-ui/climb.html) or open
[this site in Studio](https://entaxis.github.io/entaxis-ui/try.html) and choose **Evolve UI**.
In our [first layout study](records/website-study.md#recorded-observations-in-brave),
the median reduction in scrollable height was 92 CSS pixels across 126 comparisons.
We rejected a tighter layout that shrank four links.

[CLI reference](CLI.txt) · [Start with an example](website/hello/index.spec) · [Component kit](1-kit/entaxis-ui-kit.spec) · [Forms and access control](examples/form/README.md) · [Website source](website/entaxis-ui-landing.spec)

## How the products fit together

- [Entaxis UI](0-spec/) defines portable screens and actions. [Headless](2-headless/) and the [Web renderer](2-web/) read the same checked tree.
- [UI Kit](1-kit/) supplies reusable [components](https://entaxis.github.io/entaxis-ui/components.html), forms, dialogs and themes.
- [Entaxis Web](3-web/) builds sites and provides [HTTP bindings](records/review.md#direct-browser-http) for apps. The standalone web framework package is [planned](roadmap.spec).
- [UI Studio](studio/) explores states, runs keyboard walks and [verifies proposed changes](records/exploration.md#verify-a-change-in-studio). You control what gets saved.
- The [Entaxis UI SDK](#build-a-page) ships the libraries, CLI, Studio and Books together in one add-on.

The [tutorial](examples/pages/index.spec) uses one page tree for static HTML and a
[Qt 6 reader](targets/linux/README.md). See the [implementation notes](records/roadmap.md)
for current limits or [run the starter directly with Entaxis](DEVELOPMENT.md#run-the-projects-with-entaxis).

## Try an interactive page

[Books](examples/books/books-app.spec) has one JSX layout and one system. Edit a book,
change its status and choose Save or Cancel. The Web target uses a native dialog.
Headless replays the same model without a browser. The example runs offline and
resets on reload. [Build it from source](DEVELOPMENT.md#build-books-from-source)
and see [how the comparison works](records/interactions.md#one-screen-on-web-and-headless).

The [UI add-on](#build-a-page) includes Books. Follow the
[local Books walkthrough](records/interactions.md#run-and-replay-stateful-interactions-in-studio)
to run and replay keyboard walks at four screen widths. The
[hosted Studio](https://entaxis.github.io/entaxis-ui/try.html) uses the documentation site.

## See the todo app in a browser

```sh
task demo:todo
```

Open http://127.0.0.1:7430/. The command builds the service console for the shared todo list of
[todo-docker](writers/fixtures/todo-docker/README.md) with `spec build --target ui-web`, builds the
Go service from the same `todo.spec`, and serves both on one origin until Ctrl-C. Once the service
listens, it adds `milk` and `bread` and adds and completes `eggs` through the service's own API
([seed](writers/fixtures/todo-seed/README.md)), so the console opens on two open tasks, one done
and one absent (`carolNotes`), as cards with their state and fields, and a button for each event
that opens its form: `add`, `rename`, `complete`, `reopen` and `delete`. It shows each step's
move, or the refusal by name, such as `NotMember` for an actor outside the list. Another tab sees
the change after its next poll. The service keeps its state in memory only.

The command needs the [spec command line](https://github.com/entaxis/spec) on `PATH`, or its path
in `SPEC`: `SPEC=/path/to/spec task demo:todo`. It also needs Rust, Go, Node.js, and cir with
cir-read-rust on `PATH`, which write ui-layout's wasm module for `spec-ui`. Set `PORT` to
serve on another port. The service listens on 127.0.0.1:7431 (`SERVICE_PORT`).

## Use ui-web in your project

ui-web is the writer of `spec build --target ui-web`. It writes a model's pages, a service's
console and the documents of `contracts::document` as HTML with `app.css` and `app.js`. A project
outside this repository needs the [spec command line](https://github.com/entaxis/spec) at the
revision `writers/Cargo.toml` pins, Rust, [Task](https://taskfile.dev), cir with cir-read-rust on
`PATH` and a checkout of this repository. Run steps 1 and 2 in the checkout, steps 3 and 4 in your project.

1. Install the writer, the program `spec-ui`. The task writes ui-layout's wasm module with cir
   (`task layout:wasm`), builds `spec-ui` with the module inside in release mode and installs it
   to `~/.local/bin`, or to `<prefix>/bin` with `PREFIX`. That directory must be on `PATH`. The
   writer puts `graph.wasm` and `graph.mjs` beside a page that draws a graph known only at run time.

   ```sh
   task install
   PREFIX=/opt/entaxis task install
   ```

2. Install the IR, the package `ui`. A project depends on one of the two packages below, never
   on both, since each holds `ui`. An installed package cannot depend on another, so the console
   package holds the IR too.

   ```sh
   spec install .model    # entaxis-ui: the IR, for pages and documents
   spec install console   # entaxis-ui-console: the IR, the kit and the console of a service
   ```

   Each command prints the `Dependency` to copy into your manifest, with its digest. Documents
   also need spec's catalog: run `spec install spec/contracts` in a checkout of spec.

3. Declare the dependencies and the plugin in your project's `.spec`. This manifest builds the
   documents of `report.spec`:

   ```spec
   spec 0.1

   version = 2

   contracts : Dependency {
       digest = "sha256:…"
   }

   entaxisUi : Dependency {
       name = "entaxis-ui"
       digest = "sha256:…"
   }

   project : Project {
       name = "report"
       sources = ["report.spec"]
       deps = [contracts, entaxisUi]
   }

   site : Build {
       sources = ["report.spec"]
       deps = [contracts, entaxisUi]
       out = "out"
   }

   uiWeb : Plugin {
       name = "ui-web"
       version = "0.1.0"
       protocol = 3
       contributes = [Writer]
       program = "spec-ui"
   }
   ```

   `program = "spec-ui"` finds the installed writer on `PATH`. For a service's console, the
   Build depends on `entaxis-ui-console` alone, in place of `contracts` and `entaxisUi`, and
   names the service's own Build in `routesOf`. The service's Build sits in the same unit with
   the `Route` instances that name it; `spec routes --default --build <name>` prints a table to
   start from. The console calls the paths of that table and nothing else, and ui-web writes
   nothing for the service's Build.

4. Build. The pages, `app.css` and `app.js` go to `out/ui-web/`, and for a console
   `routes.json`, the route table it calls.

   ```sh
   spec check
   spec build --target ui-web
   ```

### Show recorded answers

A snapshot shows recorded answers in place of its service's and opens from disk. Declare the
recording as a resource in a unit of the Build's sources. Name it in the writer's option
`snapshot` by its qualified name (`app::answers` in a package `app`). With `output` set to
`single-file` each page is one file that holds its style sheet, its runtime and the answers:

```spec
answers : Resource {
    path = "answers.json"
    media = "application/json"
}

uiWeb : Plugin {
    name = "ui-web"
    version = "0.1.0"
    protocol = 3
    contributes = [Writer]
    program = "spec-ui"
    options = [["output", "single-file"], ["snapshot", "answers"]]
}
```

The recording is a JSON document of the format `recorded-answers/1`, which any recorder
writes. Its [schema](writers/ui-web/runtime/recorded.schema.json) is published with the writer:

```json
{
  "format": "recorded-answers/1",
  "answers": [
    {
      "method": "GET",
      "path": "api/todotasks",
      "status": 200,
      "body": [{"name": "milk", "type": "TodoTask", "state": "Open", "values": {"title": {"kind": "text", "value": "Buy oat milk"}}}]
    },
    {
      "method": "POST",
      "path": "api/todotasks/milk/complete",
      "status": 200,
      "body": {"step": 2, "instance": "milk", "event": "complete", "from": "Open", "to": "Done", "outcome": "moved"}
    },
    {
      "method": "POST",
      "path": "api/todotasks/milk/delete",
      "status": 503,
      "body": {"code": "unavailable", "error": "the service is restarting"}
    }
  ]
}
```

- `format` names the version. ui-web refuses another version, an unknown key and a broken
  answer by name and writes nothing.
- An answer gives `method` (`GET` or `POST`), `path` and `status`. `path` is relative to the
  site's root and includes the query, as the page sends it. A status from 200 to 299 needs a
  `body`, which the page decodes. Another status fails like the service's answer would.
- Each method and path has one answer, whatever the request's body.
- The page sends no request. A Query reads its answer once, and again after each command it
  reloads after. A command shows its recorded answer.
- A request without an answer shows the message `unrecorded` of its Query or form, with the
  method and path. The console and the kit's Form show `not recorded: POST api/todotasks/milk/rename`.
- Browsers refuse module scripts and fetches from `file://`, so a site of several files needs
  a server. A single file needs none. A page that draws a graph known only at run time needs
  `graph.wasm` beside it and is refused as a single file.

## Build a page

Extract [Entaxis 0.7.3](https://github.com/entaxis/entaxis/releases/tag/v0.7.3%2Bzigcore.deb06b0c.zigrealize.31137c16.systems.52ace167)
into a fresh directory. Download the [Entaxis UI 0.6.0 add-on](https://github.com/entaxis/entaxis/releases/tag/ui-v0.6.0%2Bentaxis.0.7.3)
for the same target and its `.sha256` file. The add-on includes the CLI, Studio
and Books. You can build your first page without a source checkout.

The installed checks passed on Linux x86-64, Linux Arm64 and Intel macOS.
The Apple silicon archive is available, but its native signature and Studio
checks remain unverified for this release.

Put the two add-on files in the extracted Entaxis directory and open a
terminal there. This example uses Linux x86-64. For a different platform
replace the target with `aarch64-unknown-linux-gnu`, `aarch64-apple-darwin`
or `x86_64-apple-darwin`. On macOS use `shasum -a 256 -c` for the checksum.

```sh
target=x86_64-unknown-linux-gnu
archive="entaxis-ui-0.6.0-$target.tar.gz"
sha256sum -c "$archive.sha256" &&
tar -xzf "$archive"
export ENTAXIS_HOME="$PWD"
export PATH="$ENTAXIS_HOME/bin:$PATH"
cd ..
```

Keep the installed files together. The [Linux x86-64 build](DEVELOPMENT.md#build-the-native-linux-command)
uses a compiled command planner beside the launcher. The other targets use
the installed Entaxis engine to run the same planner. All builds embed the
library definitions and browser assets. Those resources are readable.
The CLI uses the same three catalog packages for builds, tests and Studio.
These are `html`, `information` and `logic`. It loads them from the selected release.
The [optional browser checks](records/exploration.md) use the included
`entaxis-ui-browser` driver with Node.js, Playwright and Chromium.
Building pages and opening Studio work without those tools.
Use `entaxis-ui info` to see which packages your project uses.
The CLI disables automatic imports from the rest of the system catalog.
`entaxis-ui/release.json` identifies the add-on. The top-level `release.json`
describes the Entaxis toolchain. For the examples below that use this
repository, open a [matching source checkout](https://github.com/entaxis/entaxis-ui/tree/v0.6.0).

```sh
entaxis-ui init hello
entaxis-ui build hello
```

Open `build/site/index.html`. Edit the greeting in `hello/index.spec` and rebuild.
The compiler starts with `Index()` and finds the other components in package `app`.
For a custom theme, add [theme.spec](website/hello/theme.spec) beside `index.spec`.
Use another output directory for another project. The tool refuses to replace an unknown
directory or overwrite changes to generated files.

In the source checkout, `entaxis-ui build website` publishes the [component gallery](website/entaxis-ui-gallery.spec)
at `build/site/components.html`. Use a separate output directory if you have already
published a different project there. The [optional HTTP writer](records/review.md#direct-browser-http)
uses `browser-app` from the Entaxis catalog. [Browser checks](records/interactions.md)
use the tools listed in [Development](DEVELOPMENT.md).

```sh
entaxis-ui info hello
entaxis-ui test hello
entaxis-ui tree hello
entaxis-ui render hello
```

For an interpreted development build, use Go 1.23 or newer. Point `ENTAXIS_HOME` at the
unpacked [Entaxis 0.7.3 release](https://github.com/entaxis/entaxis/releases/tag/v0.7.3%2Bzigcore.deb06b0c.zigrealize.31137c16.systems.52ace167).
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
entaxis-ui random-walk examples/form --walks 100 --depth 5
```

### Develop with a live preview

[Run interactions](records/interactions.md#run-and-replay-stateful-interactions-in-studio)
discovers finite screens and application actions. Studio shows how many sites
have a model, a browser result and an independent read from the owner.
Try a local edit in Books or replay a submission against an empty, temporary
service. A connected preview never grants permission to write.
The [local IDE interface](records/roadmap.md#studio-jobs) runs the same
driver and compares measurements across revisions.

[Try Studio on this documentation site](https://entaxis.github.io/entaxis-ui/try.html)
without installing anything. Pick a page and a width. **Run scenario** builds
the docs from their published Entaxis sources. **Measurements** checks every
page at three widths. **Browser evidence** shows the independent Chromium run
at four widths. Choose **Try these steps** to open the actual page at that size.
**Evolve UI** compares layouts. **Try in this tab** changes the preview and
withdraws the published result until you undo. Reload to reset the session.

The [browser session](website/entaxis-ui-try.spec) uses the same Studio view
as `entaxis-ui dev website --ui`. Run the local command from this checkout for
source editing, automatic rebuilds and persistent changes. For the form example
use the following commands.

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

**Components** lists declarations and their uses. **Source** opens the original
JSX declaration at its file and line. Published page owners also link the
component tree, affected controls and comparisons to their declarations.
**Declared scenarios** runs the selected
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
**Discard** closes the proposal. With the [local browser driver](records/exploration.md#verify-a-change-in-studio),
**Verify change** rebuilds and replays both versions in Chromium. A regression or
a changed control without a matching check blocks **Accept**. Retry can leave
affected pages unchanged and rerun the comparison on the whole application.
**Accept** saves the verified spacing proposal in `entaxis.ui.css`, which build
and render include automatically. Studio rebuilds the saved project and checks it again.
**Undo** restores the previous file while the session and source still match.
The [form publisher](examples/form/entaxis-ui-form-site.spec) also offers
**Optimize compact** for a named objective that edits its parameter defaults.
See [how the scores work](records/scenarios.md#tunable-layouts-and-components).

The local process is `entaxis-systems serve`. It chooses a free loopback port.
Use `--port N` to fix the port, `--no-open` to print the link, and Ctrl+C to stop.
Use trusted projects on a private workstation. The local API serves source files.

### Run scenarios offline

From the [matching source checkout](#build-a-page), open the form example
with the installed SDK.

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
the system's sources on the first run. Keep the review in the private cache or
set `--out` to a directory outside your site and its `assets/` folder. Studio
rejects output inside project assets. A build also refuses copied Studio
reviews there. Run the command again after editing the project.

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
