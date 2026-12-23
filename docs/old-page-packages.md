# What replaces each old page package

For the gap `entaxis-ui-old-page-packages-have-no-route`. Read on 22 December 2026 and not run: this repository at
`49b257f`, the old catalog at `4aa6a054`, spec-formats at `618ca90`. Ring, page icon and fonts were checked again
at `6948357`. No repository of a user was read, so the list cannot say which parts a user calls.

- The old pages are JSX. The seven catalog packages and the two writers hold 65 `.jsx` files with 2,028 lines,
  so one reader can take them as input.
- No tool takes them today. The converter of the old language leaves components, screens and brands to this
  repository. The reader `jsx` refuses what they are made of: HTML kinds, `doctype`, `let`, function calls and
  conditional values (`writers/fixtures/jsx/refusals/04`, `06`, `47`, `54`, `71`).
- This repository decided to take them in ([jsx-corpus.md](../records/jsx-corpus.md), Decisions taken, 1, 5 and 6).
- A component calls functions of its package on nearly every line. So the command has two parts: the
  functions through `spec read systems1`, the components through `spec read jsx`.

## Each package

**There**: the new line has it. **Part**: some of it. **None**: nothing yet.

| Package | There | Part or none |
|---|---|---|
| views-kit | Frame, navigation, brand, build stamp, tiles, badges, chips, meter, ring, status, theme tokens, page icon, fonts | Text functions go with their callers |
| consumer-site | Several linked pages, one `ui::Page` for each file; the parts of its home page | "Declare which systems are shown and get the site" waits for `entaxis-ui-page-from-evaluated-values`. The checks of the finished site: none |
| layering-views | Tables, lists, cards | The diagram of layers: `ui::Diagram` draws a state machine only. No repo map goes into the core kit (the owner). The facts are queries over a workspace: Spec's |
| browser-app | Screens, forms, live values, refusals by name | An app over the routes of a service, given as a value: `http_app_script` in `served/entaxis-ui-http-web.spec`. The parts of an app and its credential: none |
| brand | Palette, type, wordmark, logo, page icon, fonts | A mark kept as data becomes an SVG file. Social image: none. Rules of voice are not UI |
| html | Not replaced, by design (org adr-0036): a page has kinds and roles, and the writer picks the elements | The map from an element to a kind: none. `canvas`, `script`, `style` and raw `svg` are refused by name |
| markdown-document | `contracts::document`, the traits `Tabled` and `Listed` | Facts from a help text, rewriting of links: spec-formats |
| entaxis-ui, its page walk and kit | `ui::Element`, `ui::Body`, `ui::Page` and their checks; 19 kit parts of the same name | `page_walk` as a function: none, the check is Spec's. LinkButton, InfoCard, ActionButton, Dialog, Tiles, Access: part |
| entaxis-ui-http-web | `ui::HttpUse`, `ui::HttpRoutePlan`; for an app of the catalog the package of the same name in `served/` | Session, identity, logout: `entaxis-ui-no-session-of-an-app` |
| BrowserProgram | | A model that runs in the page: `entaxis-ui-no-page-runs-a-model` |
| HelmTree | | Not UI: Spec's deploy or spec-formats |

## Next

1. One command for pages: `spec read jsx` on the old component files. First the map from HTML elements to kinds,
   several roots and `let`, then the calls of functions that `spec read systems1` converted. What has no kind is
   refused by name.
2. The closing test takes an example of the old catalog and never a repository of a user.
