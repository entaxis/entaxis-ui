# JSX corpus of Entaxis UI 0.6.x

This record is the acceptance corpus for the JSX reader of phase 4. The owner's rule of
2026-12-17 says the reader must accept every JSX construct that 0.6.x accepts and uses. The
counts are syntactic occurrences taken from the sources below. JSX that only appears inside
string literals is excluded, for example test strings and the website samples, which are
built from `website/entaxis-ui-gallery.spec` and `website/entaxis-ui-samples.spec`. Those two
files are counted. A one-off scanner, not kept in the repository, took the counts by parsing
every component template. No build or test ran.

## Reading source structure

The `jsx-syntax` library exposes the original field block and template through
`document::component`. Use `document::template` for markup inside a declaration.
Both use the same tag parser and byte spans as `parse`. They preserve siblings,
comments and literal text in source order. The catalog scorecard can count syntax
before it checks which components have a rendering. Use `parse` to decide if the
renderer supports a component.

## Corpus

| Part | Source | Components | Files | Tag occurrences |
|---|---|---|---|---|
| Tree | Tracked `.spec` files of this repository at `d10ca9f` | 112 (78 portable page profile, 34 host-drawn) | 31 | 1291 |
| Tutorial `8228cd1` | `spec/**/*.spec` at `8228cd133f7d1648acb6614101492634c59996da` | 47 | 2 | 454 |
| Tutorial `62f684a` | `spec/**/*.spec` at `62f684aad1b2c7af6b49b6d3d103f7353752e14d` | 45 | 3 | 455 |
| Patches | `examples/tutorial/component.patch` adds JSX to one hunk of `Card`. `examples/pages/tutorial.patch` adds no JSX; it projects the components of `examples/pages/index.spec`. | 1 | 1 | 2 |
| Catalog | `systems/specs` of the pinned Entaxis 0.7.3 release: 14 components in `std/ui-web.spec` and 169 `.jsx` component files | 183 | 170 | 2579 |

- Portable page profile: a component whose template uses only Column, Row, Grid, Text, Link,
  Host, Include, If, Else, Each and other such components, and has no `let`. `jsx_project`
  projects these. The other tree components are drawn as HTML by Core. Two tree components,
  `ChapterLink` and `TimeLead`, use a third profile: the chapter adapter
  (`fixtures/entaxis-ui-chapter-jsx.spec:74-105`) accepts Link `route`/`argument` and Column
  `width`/`gap`/`padding`, which `jsx_project` refuses.
- The tree cell shows the total, then the uses inside portable page profile components in
  parentheses. The tutorial commits overlap and are counted separately.
- At both commits the tutorial builds with Entaxis 0.3.0 (`.github/workflows/site.yml:12`),
  the legacy release this repository also pins (`Taskfile.yml:13`). A host statement about a
  construct used only in the tutorial refers to that release.
- Example locations: repository paths, `tutorial@<commit>:path:line`, and
  `catalog@0.7.3:path:line` relative to `systems/specs` of the release archive. A patch
  location is a line of the patch file.
- Citations: `A` = `0-spec/entaxis-ui-author.spec`, `P` = `0-spec/entaxis-ui-author/project.spec`,
  `V` = `0-spec/entaxis-ui-jsx.spec`, `F` = `docs/format.md` and `G` = `docs/gaps.yaml` of the
  Entaxis 0.7.3 release archive. Host means Core 0.7.3, which parses and checks every
  component. Proj means the portable page projection `jsx_project`. Core's JSX reader
  (`src/uijsx.rs`) is not public, so host citations point to the release documentation.

## 1. Construct catalog

### Elements and tags

| # | Construct | 0.6.x treatment | Tree (portable) | Tutorial 8228cd1 | Tutorial 62f684a | Patches | Catalog | Examples |
|---|---|---|---|---|---|---|---|---|
| 1 | Element tag with attributes | Host: accepted; a lowercase tag is a node, attributes checked against the element vocabulary (F:5771, F:9350, F:9351). Proj: portable kinds only (A:255), closed attribute sets (A:166, A:301). | 797 (330) | 222 | 206 | 0 | 907 | `1-kit/entaxis-ui-kit.spec:100`, `tutorial@62f684a:spec/entaxis-ui-web.spec:44`, `catalog@0.7.3:std/ui-web.spec:198` |
| 2 | Element tag without attributes | Host: accepted. Proj: refused, every portable kind needs `id` (UI002, A:305) and Include needs `name` (A:311). | 122 (0) | 76 | 60 | 1 | 785 | `2-web/entaxis-ui-code-web.spec:225`, `tutorial@62f684a:spec/examples/library-web.spec:20`, `catalog@0.7.3:std/ui-web.spec:269` |
| 3 | Portable kind (Column, Row, Grid, Text, Link, Host, Include) | Host: declared kinds (V:20-55). Proj: accepted (A:255, P:305). | 330 (330) | 0 | 0 | 0 | 0 | `1-kit/entaxis-ui-kit.spec:100` |
| 4 | HTML or SVG kind (lowercase tag) | Host: accepted when a reachable package declares the kind (F:16861; ES450 F:9350). Proj: refused, UI401 (A:273). | 589 (0) | 298 | 266 | 1 | 1692 | `2-web/entaxis-ui-code-web.spec:227`, `tutorial@62f684a:spec/entaxis-ui-web.spec:44`, `catalog@0.7.3:std/ui-web.spec:198` |
| 5 | Kind with no declaration in the loaded vocabulary (`<style>`) | Host: ES450 by the rule (F:9350), yet two released catalog files use it; how Core checks them is not established here. Proj: n/a. | 0 | 0 | 0 | 0 | 2 | `catalog@0.7.3:std/synthesis/BrowserProgramPage.jsx:15` |
| 6 | `<doctype/>` | Host: element kind with close `doctype`, written `<!doctype html>` (F:16871). Proj: refused, UI401 (A:273). | 7 (0) | 2 | 2 | 0 | 7 | `2-web/entaxis-ui-document.spec:94`, `tutorial@62f684a:spec/examples/library-web.spec:16`, `catalog@0.7.3:std/synthesis/BrowserProgramPage.jsx:8` |
| 7 | Self-closing tag `<x/>` | Host: accepted (F:5768); output form set by the kind's `close` (F:16871). Proj: accepted where the kind takes no body; Text and Link need one child (A:317). | 268 (66) | 90 | 99 | 1 | 326 | `2-web/entaxis-ui-code-web.spec:240`, `tutorial@62f684a:spec/examples/library-web.spec:16`, `catalog@0.7.3:std/ui-web.spec:184` |
| 8 | Empty element with closing tag `<x></x>` | Host: accepted. Proj: same rule as a self-closing tag. | 2 (0) | 9 | 9 | 0 | 12 | `targets/interactive/entaxis-ui-interactive/page.spec:26`, `tutorial@62f684a:spec/pages.spec:121`, `catalog@0.7.3:std/synthesis/BrowserProgramPage.jsx:23` |
| 9 | Qualified or hyphenated tag (`a.B`, `x:y`, `my-el`) | Host: the rule names a tag's last name (F:5773); not exercised. Proj: refused, a tag is a portable kind or a local component (A:273). | 0 | 0 | 0 | 0 | 0 | none |
| 10 | Closing tag naming another element | Host: refused (F:5776; ES458 for `.jsx` files, F:9358). Proj: n/a. | 0 | 0 | 0 | 0 | 0 | none |
| 11 | Fragment `<>...</>` | Host: not documented. Proj: n/a. | 0 | 0 | 0 | 0 | 0 | none |

### Attributes

| # | Construct | 0.6.x treatment | Tree (portable) | Tutorial 8228cd1 | Tutorial 62f684a | Patches | Catalog | Examples |
|---|---|---|---|---|---|---|---|---|
| 12 | String attribute `a="..."` | Host: literal value (F:5768), typed by the kind (ES452, F:9352). Proj: literal when it holds no brace; a brace starts a binding (A:83, A:185). | 1642 (872) | 333 | 298 | 0 | 1392 | `1-kit/entaxis-ui-kit.spec:100`, `tutorial@62f684a:spec/entaxis-ui-web.spec:44`, `catalog@0.7.3:std/ui-web.spec:183` |
| 13 | String `"true"`/`"false"`, also for a `bool` attribute (`hidden="true"`) | Host: accepted (in use), although `hidden` is declared `bool` (catalog `std/html.spec:29`). Proj: n/a, no portable bool attribute. | 93 (0) | 9 | 9 | 0 | 20 | `2-web/entaxis-ui-document.spec:48`, `tutorial@62f684a:spec/pages.spec:121`, `catalog@0.7.3:std/ui-web.spec:295` |
| 14 | Empty string `a=""` | Host: accepted. Proj: accepted (`variant=""`). | 6 (2) | 0 | 0 | 0 | 31 | `examples/pages/index.spec:6`, `catalog@0.7.3:domains/development-views/DvvPage.jsx:49` |
| 15 | Literal braces in a string (`source="{}"`) | Host: accepted (host-drawn components). Proj: a single brace in the token starts a binding and `{}` is refused, UI004 (A:185, A:275); the host's doubled form marks a literal brace (A:65, A:184). Not established: whether Core doubles braces that come from a string attribute. | 5 (0) | 0 | 0 | 0 | 0 | `studio/web/entaxis-ui-runner.spec:106` |
| 16 | Single-quoted attribute `a='...'` | Host: not documented. Proj: n/a. | 0 | 0 | 0 | 0 | 0 | none |
| 17 | Expression attribute `a={...}` (forms in table 1b) | Host: placeholder, parsed and name-checked (F:5768; ES453 F:9353; ES454 F:9354). Proj: field path or `true`/`false` only (A:71, A:180, A:185); otherwise UI004 (A:275). | 354 (94) | 258 | 367 | 1 | 1506 | `1-kit/entaxis-ui-kit.spec:100`, `tutorial@62f684a:spec/entaxis-ui-web.spec:43`, `catalog@0.7.3:std/ui-web.spec:176` |
| 18 | Bool attribute, name alone (`defer`) | Host: value `true` (F:5768). Proj: refused, values must be strings, UI004 (A:275). | 1 (0) | 0 | 0 | 0 | 0 | `targets/interactive/entaxis-ui-interactive/page.spec:18` |
| 19 | Bare literal `n=12` | Host: documented (F:5768). Proj: refused, UI004 (A:275). | 0 | 0 | 0 | 0 | 0 | none |
| 20 | Spread attribute `{...params}` | Host: passes the enclosing view's parameters (F:5769). Proj: no form in the host token map. | 0 | 0 | 0 | 0 | 0 | none |
| 21 | Hyphenated name (`data-*`, `aria-*`, `stroke-width`) | Host: accepted; `data-*` and `aria-*` declared as prefixes (F:16869). Proj: refused, UI401 (A:301). | 78 (0) | 58 | 96 | 0 | 166 | `2-web/entaxis-ui-document.spec:55`, `tutorial@62f684a:spec/entaxis-ui-web.spec:43`, `catalog@0.7.3:std/ui-web.spec:295` |
| 22 | Namespaced name (`xlink:href`) | Host: not documented. Proj: refused, UI401 (A:301). | 0 | 0 | 0 | 0 | 0 | none |
| 23 | `key` on an element (repeat identity) | Host: declared on `portable` (V:13) and Include (V:54). Proj: required on the Each child (A:267), length-prefixed path (P:250). | 6 (6) | 0 | 0 | 0 | 0 | `examples/pages/index.spec:43` |
| 24 | `key` as an ordinary component argument | Host: a named argument like any other (F:5774). Proj: n/a. | 0 | 0 | 0 | 0 | 10 | `catalog@0.7.3:std/web/WebBody.jsx:29` |
| 25 | Event or action binding `onClick={v.approve}` | Host: binds a view action for a view-bound component (F:2959); ES463 for an event the kind does not raise (F:9363). Proj: refused, UI401 (A:301). | 0 | 0 | 0 | 0 | 0 | none |
| 26 | String literal for a non-String parameter (`size="28"` for `Int`) | Host: accepted by the tutorial's Core 0.3.0 (in use there only). Proj: n/a. | 0 | 1 | 1 | 0 | 0 | `tutorial@62f684a:spec/pages.spec:242` |

### Children, text and whitespace

| # | Construct | 0.6.x treatment | Tree (portable) | Tutorial 8228cd1 | Tutorial 62f684a | Patches | Catalog | Examples |
|---|---|---|---|---|---|---|---|---|
| 27 | Text child (literal run) | Host: string child (F:5770). Proj: only as the one child of Text or Link (A:316) or as a component's text body (A:283); in a layout UI001 (A:322). | 427 (238) | 7 | 6 | 0 | 492 | `examples/books/books-app.spec:156`, `tutorial@62f684a:spec/examples/library-web.spec:20`, `catalog@0.7.3:std/synthesis/BrowserProgramPage.jsx:19` |
| 28 | Text and `{expr}` in one run (`Hello, {name}.`) | Host: joined into one string with `{...}` pieces (A:44). Proj: accepted, each piece a field path (A:83, A:93). | 2 (2) | 0 | 0 | 0 | 88 | `fixtures/author.spec:290`, `catalog@0.7.3:std/synthesis/BrowserProgramPage.jsx:19` |
| 29 | Space beside an interpolation (`Read {title}!`) | Host: kept (fixtures/author.spec:34). Proj: kept (A:58). | 2 (2) | 0 | 0 | 0 | 92 | `fixtures/author.spec:290`, `catalog@0.7.3:std/synthesis/BrowserProgramPage.jsx:19` |
| 30 | Apostrophe or quote in text (`world's`) | Host: accepted. Proj: literal text. | 0 | 0 | 0 | 0 | 2 | `catalog@0.7.3:domains/knowledge-sources-views/KsvIndexPage.jsx:14` |
| 31 | Expression child `{...}` (forms in table 1b) | Host: accepted (F:5770). Proj: field path inside a Text or Link run or a text body (A:185, A:317); `{children}` only as a layout's insertion point (A:199). | 131 (64) | 121 | 107 | 0 | 873 | `1-kit/entaxis-ui-kit.spec:100`, `tutorial@62f684a:spec/entaxis-ui-web.spec:44`, `catalog@0.7.3:std/ui-web.spec:177` |
| 32 | String-literal child (`{" "}`, `{"\n"}`, `{"..."}`) | Host: accepted. Proj: refused, not a field path (A:185). | 8 (0) | 3 | 3 | 0 | 153 | `studio/web/entaxis-ui-runner.spec:187`, `tutorial@62f684a:spec/pages.spec:300`, `catalog@0.7.3:domains/views-kit/VkUpdated.jsx:10` |
| 33 | Drawing-valued child (`{Comp(x)}`) | Host: a component called as a function yields a drawing; an `html` argument takes only drawings (ES467, F:9367). Proj: refused (A:185). | 0 | 0 | 0 | 0 | 116 | `catalog@0.7.3:domains/views-kit/VkBrand.jsx:35` |
| 34 | Text or `{expr}` beside elements in one body | Host: accepted. Proj: refused, Text takes one string (A:317) and layouts take elements (A:322). | 9 (0) | 4 | 4 | 0 | 216 | `2-web/entaxis-ui-document/forms.spec:110`, `tutorial@62f684a:spec/pages.spec:300`, `catalog@0.7.3:std/ui-web.spec:314` |
| 35 | Spread child `{...list}` | Host: the elements of a list (F:5770). Proj: n/a. | 0 | 0 | 0 | 0 | 0 | none |
| 36 | Indentation-only whitespace between nodes | Host: dropped; the multi-line kit layouts pass the projection's element-only check (A:322, 1-kit/entaxis-ui-kit.spec:135). Proj: never sees it. | 1621 (634) | 291 | 274 | 0 | 3838 | `1-kit/entaxis-ui-kit.spec:135`, `tutorial@62f684a:spec/entaxis-ui-web.spec:43`, `catalog@0.7.3:std/ui-web.spec:176` |
| 37 | Inline whitespace-only run between two nodes (`{a} <code>`) | Host: accepted; whether the space survives is not established here. Proj: n/a. | 0 | 2 | 2 | 0 | 3 | `tutorial@62f684a:spec/pages.spec:552`, `catalog@0.7.3:std/synthesis/BrowserProgramPage.jsx:23` |
| 38 | Text run spanning lines | Host: not exercised; the design asks for LF normalisation (entaxis-ui.md:173). Proj: n/a. | 0 | 0 | 0 | 0 | 0 | none |
| 39 | HTML entity (`&amp;`) | Host: not documented; output escapes text (F:7854). Proj: n/a. | 0 | 0 | 0 | 0 | 0 | none |
| 40 | Doubled braces `{{` `}}` in markup | Host: not documented in JSX source; the doubled form is the host token's literal brace (A:184). Proj: the token `{{` is a literal brace (A:65). | 0 | 0 | 0 | 0 | 0 | none |
| 41 | Comment in markup (`//`, `/* */`, `{/* */}`, `<!-- -->`) | Host: the reader takes `//` and `/* */` between attributes and top nodes and drops them (docs/gaps/fmt-markup-comment-refused.yaml). Proj: never sees them. | 0 | 0 | 0 | 0 | 0 | none |

### Control flow

| # | Construct | 0.6.x treatment | Tree (portable) | Tutorial 8228cd1 | Tutorial 62f684a | Patches | Catalog | Examples |
|---|---|---|---|---|---|---|---|---|
| 42 | `<If test={...}>` | Host: accepted (token `{if, then, else}`, A:120). Proj: accepted with a field-path test (A:261), only the chosen branch binds (P:473). | 88 (14) | 51 | 75 | 0 | 288 | `1-kit/entaxis-ui-kit/layout.spec:35`, `tutorial@62f684a:spec/entaxis-ui-web.spec:42`, `catalog@0.7.3:std/ui-web.spec:176` |
| 43 | `<If>` with `<Else>` | Host: Else only inside If (ES459, F:9359). Proj: accepted (A:122, P:478). | 19 (11) | 3 | 4 | 0 | 159 | `1-kit/entaxis-ui-kit/layout.spec:35`, `tutorial@62f684a:spec/entaxis-ui-web.spec:42`, `catalog@0.7.3:std/ui-web.spec:217` |
| 44 | `<Else>` outside an `<If>` | Host: refused, ES459 (F:9359). Proj: n/a. | 0 | 0 | 0 | 0 | 0 | none |
| 45 | If directly inside If or Else | Host: accepted. Proj: accepted. | 23 (5) | 0 | 1 | 0 | 59 | `2-web/entaxis-ui-document.spec:67`, `tutorial@62f684a:spec/pages.spec:164`, `catalog@0.7.3:std/ui-web.spec:217` |
| 46 | If as a template root | Host: accepted. Proj: accepted; one root If may guard a forwarding wrapper (A:240). | 35 (2) | 23 | 49 | 0 | 54 | `1-kit/entaxis-ui-kit/layout.spec:35`, `tutorial@62f684a:spec/entaxis-ui-web.spec:39`, `catalog@0.7.3:std/ui-web.spec:176` |
| 47 | If test other than a field path (operator, call, `let.x`, index) | Host: accepted. Proj: refused, UI004 (A:261-264). | 70 (0) | 46 | 70 | 0 | 281 | `2-web/entaxis-ui-document.spec:43`, `tutorial@62f684a:spec/entaxis-ui-web.spec:42`, `catalog@0.7.3:std/ui-web.spec:217` |
| 48 | `<Each of={...} as="x">` | Host: accepted (token `{each, as, children}`, A:132). Proj: field-path `of`, one child with `key={path}` (A:266, UI012), at most 256 items (P:275), unique keys (P:282). | 23 (6) | 39 | 38 | 0 | 173 | `2-web/entaxis-ui-code-web.spec:226`, `tutorial@62f684a:spec/entaxis-ui-web.spec:41`, `catalog@0.7.3:std/ui-web.spec:183` |
| 49 | Each with one keyed child | Host: accepted. Proj: accepted. | 6 (6) | 0 | 0 | 0 | 0 | `examples/pages/index.spec:43` |
| 50 | Each with one unkeyed child | Host: accepted. Proj: refused, UI012 (A:267). | 16 (0) | 37 | 36 | 0 | 149 | `2-web/entaxis-ui-code-web.spec:226`, `tutorial@62f684a:spec/entaxis-ui-web.spec:41`, `catalog@0.7.3:std/ui-web.spec:183` |
| 51 | Each with several children | Host: accepted. Proj: refused, UI012 (A:267). | 1 (0) | 2 | 2 | 0 | 24 | `2-web/entaxis-ui-document/tabs.spec:40`, `tutorial@62f684a:spec/pages.spec:469`, `catalog@0.7.3:std/ui-web.spec:312` |
| 52 | Each inside Each | Host: accepted. Proj: accepted within the depth bound (P:183). | 1 (0) | 0 | 0 | 0 | 3 | `website/entaxis-ui-site/climb.spec:111`, `catalog@0.7.3:domains/product-catalog-views/PcvMatrix.jsx:29` |
| 53 | Each over a computed list (`of={f(x)}`, `of={let.x}`, literal) | Host: accepted. Proj: refused, UI012 (A:267). | 12 (0) | 4 | 5 | 0 | 143 | `2-web/entaxis-ui-code-web.spec:226`, `tutorial@62f684a:spec/pages.spec:150`, `catalog@0.7.3:std/ui-web.spec:275` |
| 54 | Value conditional `if(c, a, b)` in an attribute or child | Host: accepted (in use). Proj: refused (A:185). | 0 | 0 | 0 | 0 | 110 | `catalog@0.7.3:std/ui-web.spec:305` |
| 55 | JSX inside an expression (`{c && <X/>}`, `map(xs, ...)` returning JSX) | Host: not documented; a `let` choosing between drawings broke (G:34628). Proj: n/a. | 0 | 0 | 0 | 0 | 0 | none |

### Composition

| # | Construct | 0.6.x treatment | Tree (portable) | Tutorial 8228cd1 | Tutorial 62f684a | Patches | Catalog | Examples |
|---|---|---|---|---|---|---|---|---|
| 56 | Component call `<Comp a=.../>` | Host: call with the attributes as named arguments, `children` the body (F:5773). Proj: local components (A:273), attributes equal to the parameters (A:288), no builtin names (P:587). | 235 (179) | 61 | 70 | 1 | 257 | `1-kit/entaxis-ui-kit.spec:136`, `tutorial@62f684a:spec/pages.spec:126`, `catalog@0.7.3:std/ui-web.spec:184` |
| 57 | Call with no body | Host: accepted. Proj: accepted when the callee has no `children` (A:285). | 74 (18) | 61 | 70 | 1 | 192 | `2-web/entaxis-ui-code-web.spec:240`, `tutorial@62f684a:spec/pages.spec:126`, `catalog@0.7.3:std/ui-web.spec:184` |
| 58 | Call with a text body | Host: body bound to `children`. Proj: `children: html` and one string child (A:283), bound once in the caller's scope (P:388). | 99 (99) | 0 | 0 | 0 | 41 | `1-kit/entaxis-ui-kit.spec:136`, `catalog@0.7.3:domains/development-views/DvvPage.jsx:28` |
| 59 | Call with an element body | Host: body passed as `children` (F:5774), a drawing (ES467, F:9367). Proj: only into a forwarding callee (A:235, A:280). | 62 (62) | 0 | 0 | 0 | 24 | `examples/books/books-app.spec:158`, `catalog@0.7.3:std/web/WebPage.jsx:14` |
| 60 | Call inside another call's body (nesting) | Host: accepted. Proj: accepted; inserted elements keep the caller's data (P:229). | 92 (92) | 0 | 0 | 0 | 18 | `examples/books/books-app.spec:156`, `catalog@0.7.3:std/web/WebPage.jsx:15` |
| 61 | `{children}` insertion point | Host: `html` argument. Proj: exactly one, in a Column, Row or Grid, optionally under a root If, never in Each or beside text (A:199-247, P:146, P:204). | 29 (29) | 0 | 0 | 0 | 7 | `1-kit/entaxis-ui-kit.spec:100`, `catalog@0.7.3:std/web/WebDocument.jsx:42` |
| 62 | `children: html` parameter | Host: accepted. Proj: text body or forwarding wrapper (A:235, A:283). | 29 (29) | 0 | 0 | 0 | 7 | `1-kit/entaxis-ui-kit.spec:99`, `catalog@0.7.3:std/web/WebDocument.jsx:1` |
| 63 | Named slot `<Slot name=...>` (definition side) | Host: slot of a renderer component (F:16815; ES455 for a missing slot, F:9355). Proj: refused, UI401 (A:273). | 0 | 0 | 0 | 0 | 3 | `catalog@0.7.3:std/ui/card.jsx:34` |
| 64 | Named slot at the call site (design section 4) | Host: not documented. Proj: not implemented (entaxis-ui.md:188 calls it a later extension). | 0 | 0 | 0 | 0 | 0 | none |
| 65 | `<Include name=... key=.../>` | Host: declared kind (V:53). Proj: supplied or checked subtree (P:441-468). | 9 (9) | 0 | 0 | 0 | 0 | `examples/pages/index.spec:13` |
| 66 | `<Host name=.../>` | Host: declared kind (V:47). Proj: target capability (A:309), becomes a Slot node (P:343). | 38 (38) | 0 | 0 | 0 | 0 | `examples/pages/index.spec:8` |

### Declaration forms

| # | Construct | 0.6.x treatment | Tree (portable) | Tutorial 8228cd1 | Tutorial 62f684a | Patches | Catalog | Examples |
|---|---|---|---|---|---|---|---|---|
| 67 | `component Name(args) { ... }` in a `.spec` file | Host: kernel component with a template (F:16819). Proj: read with `decl("component:...")` (A:39). | 112 (78) | 47 | 45 | 1 | 14 | `1-kit/entaxis-ui-kit.spec:99`, `tutorial@62f684a:spec/entaxis-ui-web.spec:38`, `catalog@0.7.3:std/ui-web.spec:130` |
| 68 | `.jsx` component file with a YAML field block | Host: component file (F:867; ES457 F:9357, ES458 F:9358). Proj: n/a in the corpus. | 0 | 0 | 0 | 0 | 169 | `catalog@0.7.3:std/ui/UiIcon.jsx:1` |
| 69 | Several top-level nodes | Host: accepted. Proj: refused, one root, UI001 (P:174). | 13 (0) | 5 | 7 | 0 | 19 | `2-web/entaxis-ui-document.spec:35`, `tutorial@62f684a:spec/examples/library-web.spec:15`, `catalog@0.7.3:std/synthesis/BrowserProgramPage.jsx:1` |
| 70 | `let` before the template (`.spec`) | Host: kernel `let` (F:16828). Proj: refused, UI001 (P:173). | 17 (0) | 9 | 15 | 1 | 1 | `2-web/entaxis-ui-document.spec:36`, `tutorial@62f684a:spec/pages.spec:155`, `catalog@0.7.3:std/ui-web.spec:131` |
| 71 | `let:` in a `.jsx` field block | Host: kernel `let` (F:16828). Proj: n/a. | 0 | 0 | 0 | 0 | 230 | `catalog@0.7.3:std/ui/UiIcon.jsx:7` |
| 72 | Component without parameters | Host: accepted; a call has a null body (studio/web/entaxis-ui-sandbox.spec:41). Proj: accepted. | 37 (28) | 1 | 1 | 0 | 0 | `examples/books/books-app.spec:154`, `tutorial@62f684a:spec/pages.spec:279` |
| 73 | View binding (`for ...`, `view`) or `state { }` | Host: kernel `view` and `state` (F:16820, F:16825). Proj: refused, UI001 (P:173). | 0 | 0 | 0 | 0 | 0 | none |
| 74 | Template that is a lone `{expr}` | Host: not cut as JSX (G:34631). Proj: n/a. | 0 | 0 | 0 | 0 | 0 | none |

### 1b. Expression forms inside braces

Cells give attribute/child uses. If `test` and Each `of` count as attributes. The tree cell
adds the portable page profile uses in parentheses.

| Form | Tree | Tutorial 8228cd1 | Tutorial 62f684a | Patches | Catalog | Proj | Examples |
|---|---|---|---|---|---|---|---|
| Field path `a.b.c` | 209/71 (92/35) | 184/109 | 227/95 | 0 | 333/192 | accepted (A:180) | `1-kit/entaxis-ui-kit.spec:100`, `tutorial@62f684a:spec/entaxis-ui-web.spec:43` |
| `let.x` reference | 25/3 (0/0) | 6/1 | 47/1 | 1/0 | 128/20 | refused, `let` is refused (P:173) | `2-web/entaxis-ui-document.spec:48`, `tutorial@62f684a:spec/pages.spec:170` |
| Indexed path `a[i].b` | 8/1 (0/0) | 0/2 | 0/2 | 0 | 16/13 | refused (A:180) | `2-web/entaxis-ui-document/tabs.spec:41`, `tutorial@62f684a:spec/pages.spec:431` |
| Function call `f(x)` | 13/10 (0/0) | 6/0 | 11/0 | 0 | 517/278 | refused, UI004 (A:108, A:275) | `2-web/entaxis-ui-code-web.spec:226`, `tutorial@62f684a:spec/entaxis-ui-web.spec:47` |
| `if(c, a, b)` call | 0 | 0 | 0 | 0 | 60/50 | refused (A:185) | `catalog@0.7.3:std/ui-web.spec:305` |
| Component called as a function `Comp(x)` | 0 | 0 | 0 | 0 | 2/116 | refused (A:185) | `catalog@0.7.3:std/web/WebPage.jsx:14` |
| Operator expression (`a == b`, `a + b`, `!a`) | 80/9 (0/0) | 47/6 | 69/6 | 0 | 310/44 | refused (A:185) | `2-web/entaxis-ui-document.spec:43`, `tutorial@62f684a:spec/entaxis-ui-web.spec:42` |
| Template literal `` `a${b}` `` | 0 | 15/0 | 13/0 | 0 | 121/0 | refused (A:185) | `tutorial@62f684a:spec/pages.spec:340`, `catalog@0.7.3:std/ui/badge.jsx:35` |
| String literal | 0/8 (0/0) | 0/3 | 0/3 | 0 | 0/153 | refused (A:185) | `studio/web/entaxis-ui-runner.spec:187`, `tutorial@62f684a:spec/pages.spec:300` |
| `true` / `false` | 6/0 (2/0) | 0 | 0 | 0 | 10/0 | component argument accepted (A:71); on a portable kind refused, UI004 (P:312) | `2-web/entaxis-ui-document.spec:44`, `catalog@0.7.3:domains/knowledge-sources-views/KsvMigrationPage.jsx:32` |
| Number | 13/0 (0/0) | 0 | 0 | 0 | 5/0 | refused, values must be strings (A:275) | `studio/web/entaxis-ui-runner.spec:95`, `catalog@0.7.3:domains/development-views/DvvMetric.jsx:24` |
| `null` | 0 | 0 | 0 | 0 | 1/0 | refused (A:185) | `catalog@0.7.3:domains/development-views/DvvPage.jsx:66` |
| List literal `[...]` | 0 | 0 | 0 | 0 | 3/0 | refused (A:185) | `catalog@0.7.3:domains/development-views/DvvProcess.jsx:53` |
| `children` | 0/29 (0/29) | 0 | 0 | 0 | 0/7 | insertion point (A:199) or text body (A:283) | `1-kit/entaxis-ui-kit.spec:100`, `catalog@0.7.3:std/web/WebDocument.jsx:42` |

Features inside attribute and child expressions, counted once per expression:

| Feature | Tree | Tutorial 8228cd1 | Tutorial 62f684a | Patches | Catalog | Examples |
|---|---|---|---|---|---|---|
| Closure in pipe form | 6 (0) | 0 | 0 | 0 | 23 | `2-web/entaxis-ui-document.spec:70`, `catalog@0.7.3:std/ui-web/UcAction.jsx:8` |
| Arrow closure `x => ...` | 0 | 0 | 0 | 0 | 110 | `catalog@0.7.3:std/ui-web/UcGraphic.jsx:7` |
| Negation `!` | 3 (0) | 1 | 1 | 0 | 82 | `targets/interactive/entaxis-ui-interactive/page.spec:34`, `tutorial@62f684a:spec/pages.spec:606` |
| `if(...)` anywhere inside | 0 | 0 | 0 | 0 | 141 | `catalog@0.7.3:std/ui-web.spec:305` |
| Template literal anywhere inside | 0 | 15 | 13 | 0 | 121 | `tutorial@62f684a:spec/pages.spec:340`, `catalog@0.7.3:std/ui/badge.jsx:35` |
| Qualified name `pkg::f` | 0 | 0 | 0 | 0 | 0 | none |
| Expression spanning lines | 0 | 0 | 0 | 0 | 0 | none |

All expressions are Entaxis expressions. The reader must delimit them, including nested
braces, strings, template literals and closures, and hand them to the expression parser.

## 2. Element vocabulary

### Portable kinds (`0-spec/entaxis-ui-jsx.spec`)

All uses are in the tree, all inside portable page profile components. The tutorial and the
catalog use none of these kinds.

| Kind | Line | Declared attributes (all `string`) | Proj allows (A:166) | Uses | Attribute uses |
|---|---|---|---|---|---|
| portable | V:6 | id, role, control, variant, key, label, layout | abstract | n/a | n/a |
| Column | V:20 | portable + width, gap, padding | id, role, control, variant, key, label, layout | 78 | id 78, variant 33, role 29, label 9, control 6, key 2, gap 1, layout 1, padding 1, width 1 |
| Row | V:26 | portable | id, role, control, variant, key, label, layout | 18 | id 18, variant 12, role 7, label 2, layout 2, key 1 |
| Grid | V:31 | portable | id, role, control, variant, key, label, layout | 2 | id 2, label 1, role 1, variant 1 |
| Text | V:36 | portable | id, role, control, variant, key, label, layout | 145 | id 145, role 52, variant 36, control 6, label 2 |
| Link | V:41 | portable + route, argument, href | id, role, control, variant, key, label, layout, href | 40 | id 40, href 39, variant 22, argument 1, key 1, label 1, role 1, route 1 |
| Host | V:47 | portable + name, href, text | id, role, control, variant, key, label, layout, name, text, href | 38 | id 38, name 38, role 13, label 11, variant 7, href 1, text 1 |
| Include | V:53 | name, key | name, key | 9 | name 9, key 2 |

Column `width`/`gap`/`padding` and Link `route`/`argument` are declared but outside the
projection's attribute sets. Each has one use, in the chapter adapter fixture
(`fixtures/entaxis-ui-chapter-jsx.spec:187-188`).

Control tags have no element declaration. Core reads them; their projection tokens are at
A:120-139.

| Tag | Attributes | Tree (portable) | Tutorial 8228cd1 | Tutorial 62f684a | Catalog |
|---|---|---|---|---|---|
| If | `test` | 88 (14) | 51 | 75 | 288 |
| Else | none | 19 (11) | 3 | 4 | 159 |
| Each | `of`, `as` | 23 (6) | 39 | 38 | 173 |
| Slot | `name` | 0 (0) | 0 | 0 | 3 |

### Kit components (`1-kit/entaxis-ui-kit.spec` and its parts)

Kit components are JSX components, not element kinds. All uses are in the tree. The
tutorial's own `Heading`, `Code` and `Card` are different components with the same names.
A text body binds `children` as one text run. A forwarding body inserts the caller's elements
at `{children}`.

| Component | Declared at | Parameters | Body | Root | Uses | Attribute uses |
|---|---|---|---|---|---|---|
| Code | `1-kit/entaxis-ui-kit.spec:99` | id: String, filename: String, language: String, children: html | text | Text role=code | 16 | filename 16, id 16, language 16 |
| Heading | `1-kit/entaxis-ui-kit.spec:104` | id: String, children: html | text | Text role=heading | 9 | id 9 |
| Subheading | `1-kit/entaxis-ui-kit.spec:109` | id: String, children: html | text | Text role=subheading | 8 | id 8 |
| Paragraph | `1-kit/entaxis-ui-kit.spec:114` | id: String, children: html | text | Text role=paragraph | 12 | id 12 |
| Badge | `1-kit/entaxis-ui-kit.spec:119` | id: String, children: html | text | Text role=paragraph | 11 | id 11 |
| TextLink | `1-kit/entaxis-ui-kit.spec:124` | id: String, href: String, children: html | text | Link | 4 | href 4, id 4 |
| LinkButton | `1-kit/entaxis-ui-kit.spec:129` | id: String, href: String, children: html | text | Link | 2 | href 2, id 2 |
| InfoCard | `1-kit/entaxis-ui-kit.spec:134` | id: String, title_id: String, text_id: String, title: String, children: html | text | Column with Subheading and Paragraph | 4 | id 4, text_id 4, title 4, title_id 4 |
| Form | `1-kit/entaxis-ui-kit/forms.spec:4` | id: String, label: String, children: html | forwarding | Column control=Form | 11 | id 11, label 11 |
| TextField | `1-kit/entaxis-ui-kit/forms.spec:9` | id: String, label: String, children: html | text | Text control=TextField | 5 | id 5, label 5 |
| Checkbox | `1-kit/entaxis-ui-kit/forms.spec:14` | id: String, children: html | text | Text control=Checkbox | 3 | id 3 |
| SubmitButton | `1-kit/entaxis-ui-kit/forms.spec:19` | id: String, children: html | text | Text control=SubmitButton | 6 | id 6 |
| ActionButton | `1-kit/entaxis-ui-kit/forms.spec:24` | id: String, children: html | text | Text control=ActionButton | 8 | id 8 |
| AccessNotice | `1-kit/entaxis-ui-kit/forms.spec:29` | id: String, children: html | text | Text control=AccessNotice | 7 | id 7 |
| Dialog | `1-kit/entaxis-ui-kit/forms.spec:34` | id: String, label: String, children: html | forwarding | Column control=Dialog | 2 | id 2, label 2 |
| Choice | `1-kit/entaxis-ui-kit/forms.spec:39` | id: String, label: String, children: html | forwarding | Column control=Choice | 2 | id 2, label 2 |
| Option | `1-kit/entaxis-ui-kit/forms.spec:44` | id: String, children: html | text | Text control=Option | 4 | id 4 |
| Stack | `1-kit/entaxis-ui-kit/layout.spec:4` | id: String, children: html | forwarding | Column | 4 | id 4 |
| Inline | `1-kit/entaxis-ui-kit/layout.spec:9` | id: String, children: html | forwarding | Row | 5 | id 5 |
| Tiles | `1-kit/entaxis-ui-kit/layout.spec:14` | id: String, children: html | forwarding | Grid | 1 | id 1 |
| Card | `1-kit/entaxis-ui-kit/layout.spec:19` | id: String, children: html | forwarding | Column | 10 | id 10 |
| Tabs | `1-kit/entaxis-ui-kit/layout.spec:24` | id: String, label: String, children: html | forwarding | Column control=Tabs | 5 | id 5, label 5 |
| Tab | `1-kit/entaxis-ui-kit/layout.spec:29` | id: String, label: String, children: html | forwarding | Column control=Tab | 11 | id 11, label 11 |
| Access | `1-kit/entaxis-ui-kit/layout.spec:34` | id: String, allowed: Bool, denied: String, children: html | forwarding | If over Column, Else AccessNotice | 3 | allowed 3, denied 3, id 3 |
| Collection | `1-kit/entaxis-ui-kit/layout.spec:44` | id: String, label: String, children: html | forwarding | Column control=Collection | 2 | id 2, label 2 |

### Other kinds used

These are HTML and SVG kinds from the catalog's `std/html.spec`, local declarations (`pre`,
`dialog`, `fieldset`, `legend`, `script`) and `doctype`. Counts are
tree/8228cd1/62f684a/patches/catalog. Portable page profile components use none of them.

`span` 31/54/46/0/159, `p` 70/30/23/0/152, `div` 131/22/19/0/86, `section` 22/5/3/0/93, `li`
1/18/17/1/76, `th` 0/1/1/0/99, `a` 11/15/11/0/62, `code` 1/17/15/0/55, `td` 0/1/1/0/86, `h2`
12/2/2/0/69, `ul` 1/11/11/0/60, `button` 45/8/8/0/2, `tr` 0/2/2/0/54, `b` 0/0/0/0/49, `h3`
8/2/2/0/34, `dd` 4/1/1/0/38, `dt` 4/1/1/0/36, `label` 28/3/3/0/8, `meta` 13/5/5/0/19, `h1`
9/3/2/0/23, `path` 0/8/8/0/20, `script` 23/3/3/0/5, `text` 0/2/2/0/30, `input` 16/5/5/0/5, `ol`
3/9/8/0/11, `i` 0/0/0/0/29, `table` 0/1/1/0/27, `tbody` 0/1/1/0/27, `thead` 0/1/1/0/27, `h4`
0/7/7/0/14, `article` 1/1/1/0/24, `header` 4/4/4/0/15, `option` 25/0/0/0/1, `link` 15/2/2/0/6,
`svg` 0/5/5/0/15, `title` 7/2/2/0/14, `details` 10/2/2/0/10, `summary` 10/2/2/0/10, `nav`
3/6/5/0/9, `body` 8/2/2/0/7, `circle` 0/4/4/0/11, `select` 17/0/0/0/2, `doctype` 7/2/2/0/7, `head`
7/2/2/0/7, `html` 7/2/2/0/7, `dl` 1/1/1/0/11, `main` 7/2/1/0/4, `pre` 10/1/1/0/2, `g` 0/3/3/0/7,
`rect` 0/1/1/0/11, `br` 1/0/0/0/9, `figure` 1/2/2/0/5, `img` 3/1/1/0/3, `aside` 1/3/2/0/1,
`figcaption` 0/2/2/0/3, `footer` 3/1/1/0/2, `line` 0/0/0/0/7, `marker` 0/1/1/0/5, `em` 1/2/2/0/1,
`strong` 1/2/2/0/1, `defs` 0/1/1/0/3, `form` 1/2/2/0/0, `noscript` 3/0/0/0/1, `polyline`
0/0/0/0/4, `small` 2/0/0/0/2, `hr` 0/1/1/0/1, `textarea` 2/0/0/0/1, `time` 0/0/0/0/3, `fieldset`
2/0/0/0/0, `legend` 2/0/0/0/0, `picture` 0/0/0/0/2, `source` 0/0/0/0/2, `style` 0/0/0/0/2, `audio`
0/0/0/0/1, `caption` 0/0/0/0/1, `dialog` 1/0/0/0/0, `h5` 0/0/0/0/1, `h6` 0/0/0/0/1, `output`
0/0/0/0/1, `video` 0/0/0/0/1

[The map of HTML elements](html-map.md) says which kind of the UI model each becomes.

Component tags called by name are counted in section 1. There are 214 distinct component tags,
and each resolves to a component of its own corpus part.

## 3. Source-location needs

| Feature | Reads | Granularity | Position data |
|---|---|---|---|
| `task inspect` (`Taskfile.yml:156-159`) | `eui_inspect()` (`studio/analysis/entaxis-ui-tools.spec:219-222`): `spec_tokens` over the text of `0-spec/entaxis-ui.spec` | One node record in the typed constructors `eui_chapter_definition` and `eui_borrow_definition` (`0-spec/entaxis-ui.spec:69`, `:98`). **Not JSX.** The record is found by its `id` string at brace depth 4 (`entaxis-ui-tools.spec:98-113`). | `UiSpan` line, column, byte start and end (`0-spec/entaxis-ui-engine.spec:6-11`), plus the node's dependencies |
| `task preview` and `task apply` through `edit-source` (`Taskfile.yml:161-201`) | `eui_preview` (`entaxis-ui-tools.spec:171-216`) | One string literal of one property (`label`, `text`) of one node record (`entaxis-ui-tools.spec:83-95`). **Not JSX.** | Byte range `[start, end)` of that token for the splice (`entaxis-ui-tools.spec:161-168`); sha256 of the whole source as the base revision (`Taskfile.yml:185-199`) |
| `task format-test`, `task render` (`Taskfile.yml:203-228`) | `eui_inspect()[0].span.line`, `source-map.json` | Same node records | Line before and after reformatting; the definition digest excludes positions |
| `entaxis-ui-edits.spec` | `entaxis-ui-surface` components: ordered terms and bindings (`0-spec/entaxis-ui-surface.spec:26-46`) | Term index and declaration path | None. Sites are identified by declaration paths, not source positions. |
| Screen and playback sources | `screen_definitions` (`studio/analysis/entaxis-ui-screen-tools.spec:32-37`) over `jsx_sources` (P:140-143); `runner/plan.mjs:242-253`; `ui-screen.spec:105` | One JSX component declaration | File and `span.line` of the declaration |
| Studio library "Source" dialog | `sandbox_components` (`studio/web/entaxis-ui-sandbox.spec:66-89`) to `BrowserComponent.location`; `runner/assets/library.js:41-55`, `:255-266` | One JSX component declaration | Logical archive file key, line, byte range `[start, end)` in UTF-8, used to cut the declaration text from the archived source |
| Rendered node to component link | `JsxResult.definitions` (A:15-20, P:341, P:640); `runner/assets/library.js:110-142` | One projected instance ID to its qualified component | None. This is identity, not position. |

`jsx_sources` builds `JsxSource {name, file, part, span {line, column, start, end}}`
(P:56-70). The span runs from the `component` keyword to the closing brace of the body
(P:74-92). The file is the root or a part, in `spec_source(...).parts` order with part 0 as
the root (P:95-137). Lines and columns come from Core and start at 1. Offsets are UTF-8
bytes. `fixtures/composition.spec:71-81` checks `line > 0`, `column == 1` and `end > start`.

Today no feature reads the position of an element, attribute or text run inside a JSX body.
At minimum the reader must give each component declaration its logical file, part index,
1-based line and column of the `component` keyword, and its UTF-8 byte range. It must also
keep `decl("component:<qualified>")`, or a replacement, resolvable by qualified name.

## 4. Summary

- Catalogued: 74 construct rows in section 1, plus 14 expression forms and 7 expression features
  in 1b.
- In use: 56 of 74 rows and 14 of 14 expression forms. Unused rows: 9, 10, 11, 16, 19, 20, 22, 25,
  35, 38, 39, 40, 41, 44, 55, 64, 73 and 74.
- Refused by the host (Core 0.7.3): rows 10, 44 and 74. None of them is used.
- Host treatment not established: rows 5, 9, 11, 16, 22, 37, 38, 39, 40, 55 and 64. Only rows 5
  and 37 are used and need a decision. The owner's rule does not require the unused ones.
- Used and accepted by the host, but refused by the portable page projection: 16 rows (2, 4, 6,
  18, 21, 32, 33, 34, 47, 50, 51, 53, 54, 63, 69 and 70). All their uses are in host-drawn HTML
  components (tree, tutorial, catalog). A reader limited to the projection's subset would lose
  them.
- Accepted by the projection only in a restricted form: 12 used rows (1, 7, 8, 17, 27, 28, 31, 42,
  48, 56, 59 and 61).

### Open questions for the reader design

1. Host-drawn HTML components make up 34 of the 112 tree components, all tutorial components and
   all catalog components. They use `let`, computed expressions, several roots and HTML kinds.
   Does the spec 0.1 unit keep these as host-drawn markup, or does the reader lower them too?
2. `<style>` appears in two catalog files without a declared kind (row 5). Should the reader
   check the vocabulary or leave that to the checker?
3. Whitespace-only runs between inline nodes (row 37) are significant in HTML. Does Core keep
   them, and must spec units keep them?
4. The host token puts literal text and `{...}` bindings in one string (A:44) and marks
   literal braces by doubling (A:184). This is not verified for string attributes such as
   `source="{}"` (row 15). Should spec units keep literal and expression attributes and
   text as distinct node kinds, so that no escaping is needed?
5. `.jsx` component files (169 in the catalog) have YAML field blocks with `let`, `args`,
   `takes`, `slots`, `variants`, `style` and `examples`. Are they in the reader's scope, or
   only `component` declarations in `.spec`?
6. Expressions inside braces are Entaxis expressions, including arrow and pipe closures,
   template literals and `if(...)`. Does the reader delegate them to the spec 0.1 expression
   parser unchanged?
7. Positions: only declaration-level spans are consumed today. If the binding editor
   (`inspect`/`preview`/`apply`) moves from typed constructors to JSX, it needs byte ranges per
   attribute value and text run. Should the reader record them now?

### Decisions taken

Taken by this repository's session on 2026-12-17 under the owner's rule that no feature of UI 0.6.x is lost (records/migration.md, Feature parity). The reader covers every used row of sections 1 and 1b.

1. **Host-drawn HTML components:** the reader lowers them to spec units like every other component: `let`, computed expressions, several roots and HTML kinds included. Core's HTML rendering ends at the cut-over, so the static web writer renders them.
2. **`<style>`:** the reader refuses only what 0.6.x refuses. The vocabulary check stays with the checker, as a `require` on the spec side.
3. **Whitespace between inline nodes:** kept as 0.6.x keeps it. Phase 4 compares the rendered output of every corpus component with 0.6.x, so a lost run fails the comparison.
4. **Literal and expression attributes:** distinct node kinds for literal text and `{...}` bindings in attributes and children, so no escaping is needed. A phase 4 fixture pins Core 0.7.3's handling of `source="{}"`.
5. **`.jsx` component files:** in scope, with their YAML field blocks. The catalog's 169 files are users of the 0.6.x reader.
6. **Expressions inside braces:** the reader parses the expression syntax as authored and builds spec model expressions; operator spelling such as `!` for `not` is the reader's job. The spec 0.1 grammar (`docs/grammar.md:141-152`) has no closure, template literal, conditional expression, index, division, null or local binding. The reader refuses those with a diagnostic and they go to the spec session as language requests; the reader does not emulate them.
7. **Positions:** the reader records byte ranges per attribute value and per text run now, beside the declaration spans Studio reads today.
