# The reader of the old component files

`spec read jsx` takes the component files of UI 0.6.x and writes units of this line
([html-map.md](html-map.md) says which kind each element becomes). Decision D217 in
[console-design.md](console-design.md).

    spec read jsx Page.jsx Card.jsx --out units --option package=desk --with functions.spec --with .model

An old file names its package in its first lines (`package: views-kit`). That tells the two forms apart. One
call reads files of one form. The draft `spec-plugin/4` is needed: a page shows values that the unit computes.

## What it writes

An old component computes and draws in one expression. Here the two part.

- **`<Component>.spec`**, one for each file: the component in Spec 0.3. Its one parameter is `view`, the values
  that it shows, and its expressions are paths into them.
- **`view.spec`** in `systems 2`: for each component a struct with one field for each value that it shows,
  `CardView`, and the function that fills it from the arguments of the old component, `cardView(book)`. The
  expressions are the ones of the old file. The functions that they call come from the units given with `--with`.
- **`Fragment.spec`**, when a place takes one node and the old file draws several there.

A field is named after the value and its position: `title2`, `list3`, `test4`. The project adds what the old
page got from its call: a system whose local value is the view, and a screen that passes it on
([the example](../writers/fixtures/old/page.spec), [its screen](../writers/fixtures/old/screen.spec)).

    system ShelfDesk { let view: ShelfPageView = shelfPageView(site(), shelf()); }

## Rules

- A value under a test is computed only where the test holds, as in the old page. A component called under a
  test takes a view that can be absent.
- An expression that draws is read as elements: a component called as a function, `if` with a drawing on a side,
  `join_with(map(..), "")` over a drawing, and a local value that is a drawing.
- A repetition has rows of its own, with a struct for each. Its key is the position.
- `null` is no text, no item and false, as the old page took it.
- An old component read a member that is missing as `null` (the definition, 01 §10.20.6: its scope is closed).
  A function of systems/2 reads it as unknown. So the reader writes `default(b.k, null)` where a function or
  an operator reads `b.k`, and the functions of the view unit take an unknown value.
- A component that stands in a sentence gives its runs to that sentence. One that draws nothing goes with the
  test around it, and so does an element that holds nothing. A table cell stays, because it holds a column.
- An element without an ID gets `<tag>-<n>`, a call `<name>-<n>`. A call at the root of a component adds nothing
  to the path. A link to an ID of the same file gets the whole path of that ID.
- An ID that the old file wrote stays on the page as it was, as the fragment of its element (D218). A link that
  people kept, `gaps.html#g-share-expiry`, opens the page at the same place.
- `body`, `html`, `thead` and `tbody` are frames: what they hold stays. `head` and what it holds goes, because the
  `Page` declares it. The `lang` of `html` goes too: write it as `Page.language`.

## What is refused

Each refusal names the element, the attribute or the component and its place. `--option leave=script,title,Star`
leaves the named ones out, each with a refused entry in the coverage. A name that no file has is an error, so the
list cannot outlive its reason. Nothing else is dropped without an entry.

A component that has no form here, such as a drawing, gets a file of its name from the project. The reader takes
that file in place of the old one.

It cannot do these yet:

- Two packages with a function of one name: an old call names no package.
- A link to an ID that stands inside a repetition or in another component.
- An argument that is a drawing, other than `children`.
- The text of a component as the value of a function: a component becomes a screen, and a page shows it.
  [kit-gaps.md](kit-gaps.md) section 1 says what it takes.
- `../` in an address. An address goes along as the old file computes it.

## The proof

`task writers:old` takes the page of gaps of the example `consumer-views` of the catalog, at the revision that
`Served.yml` pins: `GrvGapsPage` and the ten components that it calls. It reads them, builds the page over the
record of the example and the functions of the catalog, and opens it beside the page that the old line wrote.
Title, texts, links and landmarks are the same, in the same order, and each ID of the old page opens the new one at
the same text. The project gives the values of the site
([desk.spec](../writers/fixtures/old-catalog/desk.spec)). The catalog is private, so no file of it is kept here.

The reader ran over all 125 component files of the view packages of the catalog on 2026-12-23, each package beside the
shared kit and with what has no form left out by name. One file is refused, for a drawing among its arguments.

Two elements of the old page have no kind:

- **The picture of the brand.** An Image takes a declared resource and has no second picture for the dark look. The
  project has a `VkBrand` that shows the title alone.
- **`br`.** The model has no break in a text. The two texts stand below each other.

The rules have tests over an invented page, `writers/fixtures/old`, in `writers/ui-reader/tests/old.rs`. The same
task builds that page and holds it to `writers/ui-web/tests/golden/old-page/shelf.html`.
