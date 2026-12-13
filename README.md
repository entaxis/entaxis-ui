# Entaxis UI

Write a page in Entaxis JSX, bind public data and compile it to static HTML. Inspect the same
page as a typed tree. The [tutorial](examples/pages/index.spec) uses that tree for its website
and a [Qt 6 reader](targets/linux/README.md).

Private preview. [Start with an example](website/hello/index.spec) · [Component kit](spec/entaxis-ui-kit.spec) · [Forms and access control](examples/form/README.md) · [Website source](website/entaxis-ui-landing.spec)

## Build a page

With the preview bundle, run its `bin/entaxis-ui` directly or add the bundle's `bin` to PATH.
It includes the Entaxis tools and the catalog files used by these examples.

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

From source, use Go 1.23 or newer to build the command once. Point `ENTAXIS_HOME` at the
unpacked [Entaxis 0.6.2 release](https://github.com/entaxis/entaxis/releases/tag/v0.6.2%2Bzigcore.69c78ee6.zigrealize.534686b4.systems.7a7f6539).
Alternatively, put the release's `bin` on PATH. The Go adapter has no third-party dependencies.

```sh
go build -trimpath -o build/entaxis-ui .
export PATH="$PWD/build:$PATH"
entaxis-ui build website --out build/guide
entaxis-ui tree website --page guide.html
```

Open `build/guide/index.html` to try the three playground examples and inspect the source.
The [component library](website/entaxis-ui-gallery.spec) at `build/guide/components.html` shows
eight components beside their highlighted JSX. Compare the light and dark themes there.
The [guide](website/entaxis-ui-landing.spec) covers components, themes, data and layout.
The site uses only local resources and works with scripting disabled.

## Verify behavior

The [form](examples/form/) declares an editing contract, a stored revision and two callers
with different responsibilities. A separate service approves or rejects each pending change.
The example models that service with signed test decisions.

```sh
entaxis-ui simulate examples/form --scenario save
entaxis-ui derive examples/form
entaxis-ui random-walk examples/form --walks 100
```

The [grid experiment](spec/entaxis-ui-fitting.spec) compares a full search of the tutorial's
breakpoint choices with a bounded hill climb. Both commands report candidates. Neither edits
the project's layout.

```sh
entaxis-ui optimize --param min_card=320
entaxis-ui hill-climb --param min_card=320
```

## Implementation and evidence

- [Authoring and compiler contract](records/authoring.md) · [Design](entaxis-ui.md)
- [Tutorial and Linux comparison](records/pages.md) · [Interactive lending](examples/library/README.md)
- [Conformance and limits](records/review.md) · [Migration](records/migration.md) · [Development checks](DEVELOPMENT.md)
