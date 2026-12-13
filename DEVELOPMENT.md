# Developing Entaxis UI

The [Entaxis UI bundle](README.md) includes prebuilt commands. To work on the compiler from source,
use Go 1.23 or newer and set `ENTAXIS_HOME` to the unpacked Entaxis 0.6.2 release.
Use an absolute path. Put the release's `bin` on PATH for the direct language commands below.

```sh
go build -trimpath -o build/entaxis-ui .
build/entaxis-ui build website
build/entaxis-ui test website
go test -count=1 -v .
```

The last command checks the authoring profiles, compiler, starter, form and grid search.
To verify a built executable instead of re-entering the test binary, set `UI_CLI` to its path.
The child processes that exercise it run with an empty PATH. To run the optional browser checks,
set `UI_BROWSER=1` and provide Node, Playwright with its matching Chromium and axe-core. Set
`NODE_PATH` to their node_modules directory. `UI_ARTIFACTS=build` keeps the resulting reports.

## Reproduce the tutorial comparison

The [private layout](examples/pages/index.spec) uses the [same page vocabulary](spec/entaxis-ui/page.spec)
as [the tutorial](https://github.com/entaxis/tutorial/tree/62f684aad1b2c7af6b49b6d3d103f7353752e14d).
This comparison uses the pinned archive, its older language release, Bash,
Git, tar and patch. The standalone command does not need these inputs for a normal site.

- `ENTAXIS_HOME` points at the [0.6.2 distribution](https://github.com/entaxis/entaxis/releases/tag/v0.6.2%2Bzigcore.69c78ee6.zigrealize.534686b4.systems.7a7f6539). The Linux archive has SHA-256 `07922f64ff5c68c628863c37aff5906e9aec646dea526fa23b5cc818c8543bb3`.
- `LEGACY` points at the [0.3.0 distribution](https://github.com/entaxis/entaxis/releases/tag/v0.3.0%2Bcore.f02aa549.systems.6928f15d). The Linux archive has SHA-256 `13d00b9610517e5333a7cb04fb45c2dae6d61cc36f5497021c121bf73370c7cf`.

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
patch --batch --fuzz=0 -p1 -d "$book" < examples/pages/tutorial.patch
cp examples/pages/index.spec "$book/spec/tutorial/"
cp -R spec/entaxis-ui-jsx.spec spec/entaxis-ui-author.spec spec/entaxis-ui-author "$book/spec/"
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

To work on a portable definition before binding, use a typed `UiDefinition` with explicit node IDs, child order and references to permitted fields. The [chapter and offer](spec/entaxis-ui.spec) show the two contracts. The [portable examples](fixtures/portable.spec) show expansion, slots, named translations, keys, reordering and invalid input.

1. Call `eui_compile(definition, target)`. Resolve any findings before emission. Unsupported profiles and features produce UI401.
2. Pass the program, a public `UiSnapshot` and `eui_empty()` or the last valid tree to `eui_project`. Inspect the returned findings before replacing the view. Invalid input retains the prior tree.
3. For measured layout, pass the group path, frame, resolved lengths and intrinsic measurements to `eui_place_group`. The [layout notes](records/layout.md) describe measurement requests and breakpoints.
4. Use the typed chapter or lending adapter for the supported targets. The application owns the route registry and session. Renderers only receive the public projection.

### Edit one binding

Use the Entaxis source tools to look up the current revision and IDs.

```sh
entaxis-systems -w spec --closure entaxis-ui-tools query \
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
entaxis-systems -w spec --closure entaxis-ui-tools query \
  'input | select eui_preview(spec_source("entaxis-ui").text,it)' --in build/edit.json --lines --exit-status
```

A stale base or ambiguous mapping fails with UI501. Identical bindings produce an empty
change list. Review the semantic difference before editing the source or updating records.
