# Linux page reader

The reader takes one file in the `entaxis:pages/1` profile. A single binary opens different
editions. It needs the system Qt 6 Widgets libraries and the C++ runtime. The application uses
local data and native controls and does not start a server.

Follow the [development guide](../../DEVELOPMENT.md) to export the pinned tutorial with
Entaxis 0.3.0. Install g++, pkg-config and the Qt 6 Widgets development files.
From the repository root, compile the reader and open the exported edition.

```sh
mkdir -p build/pages
g++ -std=c++17 -fPIC -O1 -Wall -Wextra -o build/pages/entaxis-pages \
  targets/linux/pages.cpp $(pkg-config --cflags --libs Qt6Widgets)
build/pages/entaxis-pages build/tutorial-preview/build/pages.json
```

With no file argument, the reader opens `entaxis-pages/pages.json` in the user's data directory.
The default location is `~/.local/share/entaxis-pages/pages.json`.

The [page definition](https://github.com/entaxis/tutorial/blob/62f684aad1b2c7af6b49b6d3d103f7353752e14d/spec/tutorial/page.spec#L16-L52)
sets the responsive tracks. The [shared types](../../0-spec/entaxis-ui/page.spec) describe their
meaning, node identity and the admitted content. Each page carries a root and a public content
snapshot. The host resolves links against the edition. The application owns the destinations,
section names and labels.

- [pages.cpp](pages.cpp) validates the edition, chooses a frame, walks ordered children and
  binds native controls. Use the title search, Alt+Left and Alt+Right for navigation.
- [document.hpp](document.hpp) provides native widgets for the tutorial's formatted runs,
  code examples, tables, quotations, state graphs, recorded scenario results and release summaries.
- [verify.hpp](verify.hpp) drives the controls offscreen. It exercises a separate layout with
  renamed nodes and reordered children, rejected input, fragment navigation and RTL alignment.
- [The Entaxis observer](../../2-headless/entaxis-ui-page-check.spec) derives the expected visible
  order, roles and links from the edition and checks the widget trace.

## Supported scope

This target supports the projected page vocabulary. `Slot` binds a finite set of capabilities
for the toolbar, lead, example, note, formatted blocks and compact outline. `Card` consumes the
checked chapter view. The search matches page titles. The browser exercise shows recorded
command-line outcomes. The reader does not interpret WebAssembly, execute application operations
or implement every engine node. See the [page comparison](../../records/pages.md).
