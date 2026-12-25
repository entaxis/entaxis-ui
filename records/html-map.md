# HTML elements and the kinds of the UI model

The old page packages draw their pages with HTML elements in JSX. The writer ui-web draws screens of the
kinds in [the UI model](../.model/ir.spec). This record says which kind each HTML element becomes, what of
its attributes goes along, and what a reader refuses by name. The reader of the old component files follows it
([old-page-reader.md](old-page-reader.md)). The JSX of this line has no HTML kind
([04](../writers/fixtures/jsx/refusals/04-html-kind.jsx)).

## What was counted

The component files of the catalog at 4aa6a054: 169 files with 1,671 HTML elements and 2,304 expressions.
65 of them belong to the packages that call the old packages for whole pages. They hold 554 elements and
746 expressions. The counts below give the 65 files first and all 169 second. A one-off scan took them and
is not kept. Calls of components are not elements and are not counted.

493 of the 554 elements have a kind, and 1,456 of the 1,671. The rest is under
[What has no kind](#what-has-no-kind).

## The map

A place decides more often than a tag. "Phrases" means that an element holds only text, inline elements and
components that do.

| HTML | Where | Kind and role | 65 files | All |
|---|---|---|---|---|
| `section`, `article`, `div`, `figure`, `header` | outside the page's banner | Column, role Group; named by `aria-label` when it has one (D200) | 53 | 190 |
| `div` with `tabindex`, `role="region"` and `aria-label` around a `table` | anywhere | Column, role Group, with the label as its name, around the Table | 6 | 7 |
| `section`, `article`, `div` | holds phrases only | Text, role Paragraph | 9 | 20 |
| `header`, `nav`, `main`, `footer` | child of `body` or of a landmark | Column of role Header, Navigation, Main or Footer | 5 | 16 |
| `h1` to `h6` | | Text, role Heading, with `level` | 43 | 136 |
| `p` | holds phrases | Text, role Paragraph; role Status for `role="status"` | 39 | 149 |
| `ul`, `ol` | every item holds phrases | UnorderedList, OrderedList | 14 | 36 |
| `ul`, `ol` | an item holds a block, without a label | the same (D215) | 5 | 11 |
| `ul`, `ol` | items come from a component that writes a `li` of phrases | the same; the component's body becomes the ListItem | 5 | 22 |
| `li` | holds phrases | ListItem | 23 | 62 |
| `li` | holds a block | ListItem, whose children are the blocks (D215) | 8 | 13 |
| `dl`, `dt`, `dd` | hold phrases; a `div` around a pair is the group | DescriptionList, DescriptionGroup, DescriptionTerm, DescriptionDetails | 25 | 79 |
| `dd` | holds a block | DescriptionDetails, whose children are the blocks (D215) | 3 | 6 |
| `table`, `thead`, `tbody`, `tr`, `th`, `td`, `caption` | | Table, TableRow, HeaderCell, Cell, Caption; `thead` and `tbody` have no kind, the writer writes them | 98 | 307 |
| `details` with `summary` | | Column, control Disclosure; the text of the summary is its label, else a Summary | 14 | 17 |
| `pre`, `figcaption` | | Text of role Code; Text of role Paragraph | 0 | 3 |
| `a`, `code`, `b`, `strong`, `i`, `em`, `span`, `time`, `small` | inside phrases | a run of the text around it: Link, Code, Strong, Strong, Emphasis, Emphasis, and Plain for the last three | 117 | 319 |
| `a` | alone, outside phrases | Link | in the row above | |
| `doctype`, `html`, `head`, `body`, `meta`, `title`, `link`, `style`, `noscript` | | no element: the `Page` declares its file, title, language and theme, and the project its brand and icon | 26 | 63 |

An element that becomes a run or a text joins the texts beside it. Whitespace between them stays as UI
0.6.x keeps it ([Decisions taken](jsx-corpus.md#decisions-taken), 3).

## Attributes

| Attribute | 65 files | All | What becomes of it |
|---|---|---|---|
| `class` | 209 | 688 | No part of this map. See [Classes](#classes). |
| `href` | 37 | 68 | The destination: a document of the site, an anchor, a file beside the page or an absolute address. The model names a document from the site's root, so the reader resolves `../` against the file of the page. |
| `id` | 24 | 92 | The ID, and as it is written the fragment by which a link from outside finds the element (D218). Every element of the model needs an ID, so an element without one gets it from its place. |
| `aria-label` | 15 | 44 | The label where the kind takes one, refused by name elsewhere. |
| `role` | 15 | 27 | `status` is the role Status, `region` and `group` are Group, `img` on a drawing is refused with it. |
| `scope` | 8 | 20 | Left out: the writer writes it from the place of the header cell. |
| `aria-current` | 3 | 8 | Left out on a link: the writer marks the link to its own page (D180). |
| `lang` | 3 | 7 | The language of the page. |
| `aria-hidden`, `tabindex` | 12 | 25 | Left out with the decoration or the frame they stand on, refused by name elsewhere. |
| `title` | 13 | 22 | Refused by name. It shows a text on a pointer's hover alone, which a keyboard and a phone do not reach. |
| `style` | 11 | 40 | Refused by name. A look belongs to a component of the project's kit. |
| `datetime` | 2 | 3 | Refused by name. The text of the `time` stays. |
| `data-*` | 7 | 40 | Refused by name. They served scripts of the old page. |
| `hidden`, `aria-busy`, `aria-live` | 2 | 16 | Refused by name. A script changed them. |

The attributes of drawings, controls and page parts go with their element. What is left out or refused
stands in the reader's coverage with its place. Nothing is dropped without an entry.

## Classes

A class names a part of the old project's style sheet. The same name means different things in two
projects, so no table of this repository can say what it becomes. The project gives the reader a map from
its classes to components of its own kit, and an element whose class is not in the map becomes the kind of
the table above with an entry in the coverage. The kit has a component for the patterns that occur most in
the 65 files: Badge, StatTile, Kpi, ChipRow, Card, CardGrid, Properties, Meter, RingChart, PartsBar and Panel.

## What has no kind

61 of the 554 elements and 215 of the 1,671. The model, the reader or the project has to change for them,
or the reader refuses them by name.

| What | 65 files | All | What it needs |
|---|---|---|---|
| Drawings: `svg` and what it holds, a link in one included | 31 | 121 | No kind of their own. See [Drawings](#drawings). |
| An empty `i` or `span` with a class or a style | 11 | 30 | A decoration, such as a dot of a legend. It holds no text; the reader leaves it out with an entry. |
| An empty `span` with a name | 1 | 1 | Refused by name. Its name becomes a text or a Badge by hand. |
| An emphasis or a code inside a link, or around one | 2 | 7 | A run has one form. The link stays and the inner form is an entry in the coverage. |
| A link that holds a block | 1 | 1 | Refused by name. The title of the block becomes the link. |
| An empty `p` or `div` that a script fills | 5 | 5 | A Query of the page's transport. No reader can find it in the script. |
| `script` | 3 | 5 | Refused by name. A model that runs in the page is a gap of its own. |
| `input`, `select`, `button`, `label` and the like, and a paragraph around them | 4 | 21 | Refused by name. A control of the model sends a declared action, which the old page has in a script. |
| `picture`, `img`, `source` | 3 | 7 | An Image takes a declared resource. It has no picture for the light and one for the dark look, and no path that is computed. |
| `br`, a cell with one, and `colspan` | 0 | 15 | A `br` between two texts parts them, and each is a text of its own. Inside one it is refused by name. `colspan` is refused by name. |
| `aside`, a `summary` that holds a block | 0 | 2 | No role for the first. A Summary holds texts and pictures. |

## Drawings

A drawing that shows data belongs to a chart or a graph of the kit. A drawing that decorates is a picture
of the project. No kind of a drawing enters the model. The 65 files have four:

| Drawing | Elements | Shows | Becomes |
|---|---|---|---|
| Two progress rings, `n` of `d` | 6 | data | A Meter with the value, the range and the text beside it. A RingChart or a PartsBar when the parts of a whole are meant. |
| The diagram of layers, systems and their links | 22 | data | The kit's graph, once it draws a graph without transitions: the gap `entaxis-ui-graph-draws-state-machines-only`. For a narrow screen the page also writes the layers, their systems and links as a list, and that list carries over now. |
| The mark of a brand | 3 | nothing | A picture: the `logo` of the project's `Overlay`, or an Image of a declared resource (D161). |

The reader refuses each by the name of its component, and the project's class map names the replacement. The
other packages have 11 more, 90 elements: lines and bars over time, graphs of a plan and of a lifecycle, a
ladder of messages, and icons. The kit has bars and no line over time.

## What the reader needs beside the map

The reader of D217 has the runs, the component forms and the values below for the old files. The JSX of this line
stays as it is.

- **Runs.** JSX has no way to write a run with a form: the reader refuses a text beside elements
  ([34](../writers/fixtures/jsx/refusals/34-text-beside-elements.jsx)) although the model has the runs. A
  reader of HTML elements writes `TextRuns` units and needs no new JSX.
- **Component forms.** Local values
  ([71](../writers/fixtures/jsx/refusals/71-let-field-block.jsx)), several roots
  ([69](../writers/fixtures/jsx/refusals/69-several-roots.jsx)), a choice at the root
  ([46](../writers/fixtures/jsx/refusals/46-if-root.jsx)) and a component called as a function
  ([33](../writers/fixtures/jsx/refusals/33-component-as-function.jsx)).
- **Values.** A binding of the model is a path, a literal, a comparison, a count or a presence. Of the 746
  expressions of the 65 files 171 are paths and 51 are literals. 216 call a function, 128 compute a value,
  53 read a local value, 51 call a component as a function, 39 choose between two values and 37 fill a
  template. A value that is called or computed goes into the project's model first, and the screen reads
  the field.

The way for the 344 values that are called or computed was tried on the catalog at 4aa6a054 with the
converter `systems1-convert` of spec-formats 6a187c8 and Spec fa6c1363:

- The 65 files call 71 declared functions. The converter writes all of them as functions of `systems 2`.
  The two packages that hold most of them check with their dependencies: 0 errors.
- The other calls are built-in functions. Two of these, `decl` and `layering`, read the old world itself,
  20 calls. A page of the model gets that from an entry's parameter of type `ui::Model` (D171).
- The writer reads stored fields and refuses a derived one. A page that shows what a function computes waits
  for the gap `entaxis-ui-page-from-evaluated-values`.

## Order of the work

1. ListItem and DescriptionDetails hold elements as a Cell does (D215): done, 16 of the 77 elements that had no kind.
2. The reader takes HTML elements by this map, with the component forms above (D217): done.
3. The writer reads evaluated values, and the functions of the page stand in the unit of the project (D214): done.
4. A page of an example is read, built and compared with the old one: `task writers:old`.
5. A class map, with which a class becomes a component of the project's kit: open.
