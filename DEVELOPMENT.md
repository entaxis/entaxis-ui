# Developing Entaxis UI

This guide builds UI 0.6.x with its own release, Entaxis 0.7.3. The task files check the writers for
Entaxis Spec only: run `task check`.

## Run the projects with Entaxis

Set `ENTAXIS_HOME` to the absolute path of the unpacked Entaxis 0.7.3 release.
Put its `bin` on PATH. The following commands need only Entaxis. Start at the repository root.
Use a fresh destination for the generated site. The starter uses its default theme.
The [project manifest](entaxis.world.yaml) disables the automatic standard library for
the portable checks. The web build selects the release catalog explicitly.
The [standalone Studio fixture](testdata/studio/counter.spec) lives outside the
passing suite. Its `one` scenario passes and `needs-two` fails on purpose so the
browser can verify both outcomes.

```sh
entaxis-systems check
entaxis-realize -w "$ENTAXIS_HOME/systems/specs" -w 0-spec -w 1-kit \
  -w 2-web -w 3-web -w targets/web -w website/hello/index.spec \
  --closure entaxis-ui-starter simulate --system entaxis-ui-starter/Site \
  --scenario publish --field files --as tree --no-mark --out build/direct
```

Open `build/direct/index.html`. The [starter](3-web/starter/entaxis-ui-starter.spec)
assembles [Index](website/hello/index.spec) with the kit and renders its checked tree.
To select a custom theme replace `-w 3-web` with
`-w 3-web/entaxis-ui-publication.spec -w 3-web/starter -w website/hello/theme.spec`.

[Discover a suite](studio/analysis/entaxis-ui-discovery.spec) from a checked model.
The response gives the scenarios and source paths used by Studio. Keep it local.

```sh
entaxis-systems -w studio/analysis/entaxis-ui-discovery.spec -w examples/form \
  --closure entaxis-ui-discovery --closure entaxis-ui-form \
  query @entaxis-ui-discovery/suite --set system=entaxis-ui-form/ProfileForm --json
```

Inspect the [project boundaries](ui-proof.spec) in a Git checkout. This returns the package,
layer, source files, imports and embedded code count for each registered package.

```sh
entaxis-systems -w "$ENTAXIS_HOME/systems/specs" -w 0-spec -w 1-kit \
  -w 2-headless -w 2-web -w 3-web -w studio -w runner -w targets \
  -w fixtures -w examples/books -w website/hello/index.spec -w ui-proof.spec --closure ui-proof \
  query @ui-proof/projects --json
```

Replace the final query with `test --system ui-proof/Boundary --full` to check imports, paths
and the host language budgets. The test reads the working contents of Git-tracked paths.
Stage new files before running it. Use `test --system entaxis-ui-offline/Runtime --full` for
the packer's public source boundary and interpreter refusal cases.

## Build Books from source

Run these commands from the UI source checkout with Entaxis 0.7.3.
Set `ENTAXIS_HOME` to the Entaxis installation and put its `bin` on PATH
as shown in [setup](README.md#build-a-page). Core checks the Library system.
Realize compiles its finite graph and the JSX to local files.

```sh
mkdir -p build/books
entaxis-systems --no-stdlib -w 0-spec -w 1-kit -w examples/books/books-app.spec \
  --closure ui-books check-model ui-books/Library --no-reduce --graph build/books/graph.json
entaxis-realize --no-stdlib -w "$ENTAXIS_HOME/systems/specs" -w 0-spec -w 1-kit \
  -w 2-web -w 2-headless -w targets/web -w studio/analysis \
  -w examples/books/books-app.spec -w fixtures/books-targets.spec -w ui-preview.spec \
  --closure ui-preview simulate --system ui-preview/Preview --scenario publish \
  --field files --as tree --no-mark --out build/books/site
```

The [project directory](examples/books) is also the source of the installed
example. Its manifest selects the Library system and the change journey.
Use [Studio](records/interactions.md#run-and-replay-stateful-interactions-in-studio)
to run keyboard walks against a writable copy.

Open `build/books/site/index.html`. Try Enter on **Edit Northanger Abbey**,
change **Status** to **On loan** and save. Reopen the dialog, change the choice
and press Escape. The first book should still be on loan. Reload resets the
example. Only the files under `site/` belong in a public preview.

To inspect the Headless plan, the components and the tunables without running a browser,
use the same inputs as the second command with `entaxis-systems` and replace everything
after `--closure ui-preview` with
`query 'input | select books_review(it)' --in build/books/graph.json --lines`.
Keep these diagnostics private. The [browser comparison](records/interactions.md#one-screen-on-web-and-headless)
uses developer test dependencies. Neither the build nor the page loads those dependencies.

## Check the command planner

[Commands.plan](3-web/entaxis-ui-command.spec) selects the project, publication, test suite
and engine arguments for a decoded command. It names the embedded SDK roots and
selects the fallback theme for a starter. The same package decides when a staged
publication may replace a directory. Only five facts cross that
boundary. They describe the destination, the receipt and whether its digest matches.
The file host retains paths, receipt bytes, parameter values and the preview address.

```sh
entaxis-systems --no-stdlib -w 3-web/entaxis-ui-command.spec test --full --derived
entaxis-systems --no-stdlib -w 3-web/entaxis-ui-command.spec check-model entaxis-ui-command/Commands
```

## Build the native Linux command

On Linux x86_64, compile both operations into one program. This example verifies
publication to a new directory. The launcher needs Go 1.23 or newer at build time.
Its internal planning call uses `plan action index system scenario ui no_open port output parameters objective depth walks`.
It sends the compact manifest on one line of standard input, blank when absent.

```sh
entaxis-systems --no-stdlib -w 3-web/entaxis-ui-command.spec \
  -w "$ENTAXIS_HOME/systems/specs" --closure entaxis-ui-command --closure boundary \
  realize entaxis-ui-command/Commands --entry cli --mode machine-sys --conform \
  --out build/command -- publish false false false false false
install -m 755 build/command/machine-sys/program build/entaxis-ui-host
digest="$(sha256sum build/entaxis-ui-host)"
go build -trimpath -ldflags "-X=main.hostDigest=${digest%% *}" -o build/entaxis-ui .
build/entaxis-ui --help
go test -count=1 .
```

Install both programs next to each other in the bundle's `bin` directory. The launcher
verifies the compiled program against the linked SHA-256 digest. If either file changes,
rebuild the pair. Keep the Entaxis 0.7.3 engines and catalog in the bundle for application
builds and Studio. A consumer only invokes `entaxis-ui`.

## Check a standalone installation

The [distribution declaration](3-web/entaxis-ui-command/distribution.spec) lists the
files the Linux starter needs, including notices. Query it with

```sh
entaxis-systems --no-stdlib -w 3-web/entaxis-ui-command.spec \
  query @entaxis-ui-command/installation --json
```

The `examples` list names the files copied to the same relative paths inside
the add-on's `entaxis-ui/` directory. The [browser check](runner/review.mjs)
stages these separately from the starter and compares the walk sequence at
every width on replay. The standalone command runs with a fresh home and empty
search path.
It creates a starter, builds it, runs its scenario and renders the page. Studio
starts with only `index.spec` in the project. Chromium records the heading on
startup, after an edit, during a syntax error and after repair. Scenario replay
uses a separate fixture with synthetic review data.

With the native pair built and the [browser tools](#run-the-studio-browser-checks)
available, run the browser check and its [Entaxis assertions](ui-install.spec).

```sh
node runner/review.mjs --install build/runner-proof "$PWD/build/entaxis-ui" "$ENTAXIS_HOME" &&
  entaxis-systems --no-stdlib -w 3-web/entaxis-ui-command.spec \
    -w ui-install.spec --closure ui-install test --full
```

The first command clears the previous `build/runner-proof/install.json` and writes
a new one after recovery. The second requires that file.
It checks the installed files and environment, compares rendered and published HTML
and verifies the last good page survives a failed edit. The proof covers the Linux
starter. The release archive and the optional full catalog have separate checks.

## Build the existing launcher

For a development build, omit the digest. The launcher runs the same operations through
`entaxis-systems run --entry` with the embedded specification. Use this path when editing
the command package or targeting a platform without a verified native build.

```sh
go build -trimpath -o build/entaxis-ui .
build/entaxis-ui build website
build/entaxis-ui test website
go test -count=1 -v .
```

The Go tests check the file host, runtime integrity and source confinement.
Core runs the gallery, browser and model checks below.

## Exercise the installed command

Run from the root of the checkout after [building the pair](#build-the-native-linux-command).
The [command plan](ui-exercise.spec) exercises the installed pair, checks the source
suites and collects the reports. [Page checks](ui-exercise/page.spec) use a fresh
project with a space in its path. They verify the initial build, import boundaries,
a failed theme change, repair, protection of manual edits and a local stylesheet.
The Linux checks use `cp`, `cmp` and `ln` under `/usr/bin` to take copies, compare
bytes and create a symbolic link. The application runs with an empty `PATH`.
The [gallery gate](ui-gallery.spec) renders each published example as a standalone
project with its own home and temporary directory. Look in `build/commands/gallery.log`
for the result of each render and in `$workspace/gallery/<name>/render.json` for
its output digest. Use a fresh workspace for each run. Run one command plan at
a time per checkout, since the reports in `build/commands` are shared. Stop on
failure to exclude old reports.

```sh
(
workspace="$(mktemp -d "$PWD/build/command-home.XXXXXXXX")" || exit 1
engine="$ENTAXIS_HOME/bin/entaxis-systems"
set -- --no-stdlib -w ui-exercise.spec -w 0-spec -w 1-kit -w 2-web \
  -w targets/web -w website -w "$ENTAXIS_HOME/systems/specs" --closure ui-exercise
env -i HOME="$workspace" TMPDIR="$workspace" PATH= ENTAXIS_RUN_HOME="$workspace" \
  ENTAXIS_HOME="$ENTAXIS_HOME" "$engine" "$@" \
  observe ui-exercise/Installed -p "workspace=$workspace" -p "release=$ENTAXIS_HOME" \
  --out "$workspace/source.json" &&
"$engine" "$@" plan --from "$workspace/source.json" \
  --to ui-exercise/Captured --checked --out "$workspace/plan.json" &&
env -i HOME="$workspace" TMPDIR="$workspace" PATH= ENTAXIS_RUN_HOME="$workspace" \
  ENTAXIS_HOME="$ENTAXIS_HOME" "$engine" "$@" \
  run "$workspace/plan.json" --execute --out "$workspace/run.json" &&
"$engine" --no-stdlib -w 0-spec -w ui-results.spec --closure ui-results \
  test --except 0-spec --full
)
```

[The result checks](ui-results.spec) read the actual CLI output. They compare
the page title, tree, escaped text, theme and stylesheet. They also verify three form
outcomes, distinct derived witnesses, the random walk and three pairs of grid and
hill-climb results. Each climb must agree with the typed model at every step.
`build/commands` holds the reports, `build/form-model.json` holds the safety check.

## Run the Studio browser checks

The layout and tutorial comparisons require the browser release pinned in the
catalog. On a build host without a system installation, stage a trusted copy
in `.entaxis-run/browser` under the repository root and under `examples/tutorial`.
Put its absolute directory on PATH and set `LOCAL_CDP=1` for the checks.
This changes discovery only. The driver still refuses a different release.

The [Studio plan](ui-studio.spec) rebuilds the site, starter and form on every execution.
Run on Linux with Node, Playwright, its matching Chromium and axe-core. Set
`NODE_PATH` to their node_modules directory. The Linux proof uses GNU `cp` to copy
both fixtures and `stat` for directory modes. They are test dependencies. Only the
synthetic fixtures belong here. Keep the work directory private because the Core
record can contain files read during the run.

```sh
workspace="$(mktemp -d "$PWD/build/studio-home.XXXXXXXX")"
engine="$ENTAXIS_HOME/bin/entaxis-systems"
catalog="$ENTAXIS_HOME/systems/specs"
browsers="${PLAYWRIGHT_BROWSERS_PATH:-$HOME/.cache/ms-playwright}"
"$engine" --no-stdlib -w ui-studio.spec -w "$catalog" --closure ui-studio \
  observe ui-studio/Workspace -p "workspace=$workspace" -p "release=$ENTAXIS_HOME" \
  -p "node=$(command -v node)" -p "browsers=$browsers" -p "modules=$NODE_PATH" \
  --out "$workspace/source.json" &&
"$engine" --no-stdlib -w ui-studio.spec -w "$catalog" --closure ui-studio \
  plan --from "$workspace/source.json" --to ui-studio/Protected --checked \
  --out "$workspace/plan.json" &&
env -i HOME="$workspace" TMPDIR="$workspace" PATH= ENTAXIS_RUN_HOME="$workspace" \
  ENTAXIS_HOME="$ENTAXIS_HOME" "$engine" --no-stdlib -w ui-studio.spec -w "$catalog" \
  --closure ui-studio run "$workspace/plan.json" --execute --out "$workspace/run.json"
```

The intermediate target `ui-studio/Ready` checks the publications, directory mode,
boundaries between private and public files and automatic suite selection without
opening Chromium. The full target also checks that a manual edit survives a refused
rebuild. The browser reports are in `build/runner-proof` and `build/site-proof`.
The [standalone installation check](#check-a-standalone-installation) remains separate.

## Reproduce the tutorial comparison

The [private layout](examples/pages/index.spec) uses the [page vocabulary](0-spec/entaxis-ui/page.spec)
in a copy of [the tutorial](https://github.com/entaxis/tutorial/tree/62f684aad1b2c7af6b49b6d3d103f7353752e14d).
The patch adds the optional control field and its structural check. The comparison
requires the patched page types to match this checkout and the exported pages to
keep their original digest.
This comparison uses the pinned archive, its older language release, Bash,
Git, tar and patch. The standalone command does not need these inputs for a normal site.

- `ENTAXIS_HOME` points at the [0.7.3 distribution](https://github.com/entaxis/entaxis/releases/tag/v0.7.3%2Bzigcore.deb06b0c.zigrealize.31137c16.systems.52ace167). The Linux archive has SHA-256 `415402c8af64b255f90133d4f9da12ea89a2ff98bfd09da57d041a28a594e96b`.
- `LEGACY` points at the [0.3.0 distribution](https://github.com/entaxis/entaxis/releases/tag/v0.3.0%2Bcore.f02aa549.systems.6928f15d). The Linux archive has SHA-256 `13d00b9610517e5333a7cb04fb45c2dae6d61cc36f5497021c121bf73370c7cf`.

Download both Linux archives, check them against these digests and unpack them.

Set `TUTORIAL` to an absolute path to a clone of the tutorial containing the linked commit.
Start at this repository's root with a fresh `build/tutorial-preview`. The two exports
use the same system and scenario. Run just the first export to build the website. Run the
second for the [native reader](targets/linux/README.md).

```bash
(
set -eo pipefail
book=build/tutorial-preview
mkdir -p "$book"
git -C "$TUTORIAL" archive 62f684aad1b2c7af6b49b6d3d103f7353752e14d | tar -x -C "$book"
git apply --no-index --unidiff-zero --directory="$book" examples/pages/tutorial.patch
cmp 0-spec/entaxis-ui/page.spec "$book/spec/entaxis-ui/page.spec"
cp 0-spec/entaxis-ui/controls.spec "$book/spec/entaxis-ui/"
cp examples/pages/index.spec "$book/spec/tutorial/"
cp -R 0-spec/entaxis-ui-jsx.spec 0-spec/entaxis-ui-author.spec 0-spec/entaxis-ui-author "$book/spec/"
cd "$book"
tool="$LEGACY/bin/entaxis-realize"
catalog="$LEGACY/systems/specs"
world=(-w spec -w content -w runtime -w records -w deploy -w "$catalog/pillars" -w "$catalog/std")
for name in agentic/agentic boundary-http consensus construction database distributed governance http industry market messaging networks organization patterns software-delivery software-engineering topology traffic web-formats
do
    world+=(-w "$catalog/domains/$name.spec")
done
produce=("$tool" "${world[@]}" simulate --system tutorial/Production --scenario publish)
mkdir -p build
"${produce[@]}" --field files --as tree --out build/site
"${produce[@]}" --field edition --as json --out build/pages.json
diff -qr site build/site
sha256sum build/pages.json
)
```

The [review](records/pages.md) records the expected digest, page observations and
the purpose of `tutorial/Production`. The [chapter card comparison](examples/tutorial/README.md)
uses another revision. Its [comparison](records/tutorial/README.md) covers the original link
and the portable component. The [layout](records/layout.md) and [lending](examples/library/README.md)
fixtures have their own browser checks.

## Author a view

To work on a portable definition before binding, use a typed `UiDefinition` with explicit node IDs, child order and references to permitted fields. The [chapter and offer](0-spec/entaxis-ui.spec) show the two contracts. The [portable examples](fixtures/portable.spec) show expansion, slots, named translations, keys, reordering and invalid input.

1. Call `eui_compile(definition, target)`. Resolve any findings before emission. Unsupported profiles and features produce UI401.
2. Pass the program, a public `UiSnapshot` and `eui_empty()` or the last valid tree to `eui_project`. Inspect the returned findings before replacing the view. Invalid input retains the prior tree.
3. For measured layout, pass the group path, frame, resolved lengths and intrinsic measurements to `eui_place_group`. The [layout notes](records/layout.md) describe measurement requests and breakpoints.
4. Use the typed chapter or lending adapter for the supported targets. The application owns the route registry and session. Renderers only receive the public projection.

### Edit one binding

Use the Entaxis source tools to look up the current revision and IDs.

```sh
entaxis-systems -w 0-spec -w studio/analysis/entaxis-ui-tools.spec --closure entaxis-ui-tools query \
  'package entaxis-ui-tools | select {revision:sha256(spec_source("entaxis-ui").text),nodes:eui_inspect()}' --json
```

Save this request with that revision as `build/edit.json`.

```json
{
  "baseRevision": "sha256:<revision from inspect>",
  "component": "ChapterLink",
  "node": "lead",
  "property": "text",
  "binding": "c.minutes"
}
```

Preview the semantic difference in every binding affected by the change.

```sh
entaxis-systems -w 0-spec -w studio/analysis/entaxis-ui-tools.spec --closure entaxis-ui-tools query \
  'input | select eui_preview(spec_source("entaxis-ui").text,it)' --in build/edit.json --lines --exit-status
```

A stale base or ambiguous mapping fails with UI501. Identical bindings produce an empty
change list. Review the semantic difference before editing the source or updating records.
