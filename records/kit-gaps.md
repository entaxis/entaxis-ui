# What the kit does not have yet: five answers

Asked by the organization on 2026-12-24 for pages that move from UI 0.6.x. Read at `be92e1c`; what was run is said
at its place. Nothing of it is built. Each answer says what is there, what is missing and which form fits.

Decided by the organization on 2026-12-24: the recommended form of each, A1 for the first and A for the next three. None
is in work.

## 1. The text of a component in a step

**There is not.** An old component is also a function whose value is its markup as a text. A step may store that text,
send it or guard on it. `spec read jsx` makes a screen of a component, and a screen has no text
([old-page-reader.md](old-page-reader.md)). The converter of the old language leaves a function without a body in its
place, so `spec test` stops at each step that calls it.

**What fits: a function with a body, written by a tool.** Tried on 2026-12-24 with Spec c3e65688 on two invented
units, a step that stores the text and a step that guards on it. With the open function each fails. With this body
in its place each passes, 3 of 3:

    fn Sign(word: String) -> String { "<strong>" + html(word) + "</strong>" }

- **The escapes are there.** The built-in `html` writes `&`, `<` and `>`. The old component also wrote both quotes
  (01 §10.20.6), so a value goes through
  `replace(replace(html(value), "\"", "&quot;"), "'", "&#39;")`. An example with all five characters passes.
- **A choice and a repetition are there**: `if` and `join_with(map(..), "")`.
- **The place matters.** A second function of the name beside the open one is `duplicate-declaration`. So the tool
  that writes the function takes the place of the open one. That is the converter, which has the component and writes
  the file of the step. If this reader writes it, the converter has to leave its open function out.

What it takes, whichever tool writes it:

- A module that writes the template as one text. It starts from the template as it was read (`jsx_syntax::old::File`).
  The screens leave out decorations, empty elements and `head`, and a text must keep them.
- The rules of the definition: `null` writes nothing, a list is joined with `, `, an attribute that is `null` goes, a
  `Bool` attribute stands by its name, a literal text keeps its quotes, a component inside is a call of its text.
- Which attributes are `Bool` and which elements have no end. HTML says it for its own. A package can declare others
  (`element`), and this reader does not see them: another element is refused by name.
- **Components that stand in a `.spec` file.** Both units above have one. This reader takes component files alone, so
  it would need a second input form. The markup is the same.
- Refused by name: a value in a `script`, in a `style` or in an address (`href`, `src`, `action`), an event, and an
  attribute whose name is computed.

| | Form | Cost |
|---|---|---|
| **A1, decided** | The converter writes the function in place of the open one | The module above, there. It can use `jsx-syntax`, the parser of this repository. No name is written twice |
| A2 | This reader writes it into `view.spec` | The same module here, the second input form, and a change of the converter. The two runs have to agree on the names |
| B | The author writes it | No tool. Each template by hand, and nothing holds the escapes |
| C | A form of the language for markup as a text | A second way to write a page, against the line that a page has kinds and roles |

## 2. A page for each entry of a file of data

**There is not.** A `ui::Page` has one `file`, one `title` and one `entry`. An argument of the form `Record` names one
instance, and `Instances` gives all of them to one page. An entry of a file of data is no instance. So each entry
takes an instance, a `Page` and an `Argument` by hand, and nothing says that an entry has no page.

**There is, near it:** a page shows what a unit computes, lists included (D214), so a build has the entries. A
`contracts::document` becomes a page each, for prose and tables (D70). An `href` can be computed.

**What fits: a declaration of the pages of a list.** Its names are a proposal:

    Pages bookPages {
        entry: bookScreen;
        parameter: "book";
        items: "shelf::shelfDesk.books";
        file: bookFile;
        title: bookTitle;
    }

`items` names a list that the unit computes, `parameter` the parameter of the screen that takes one entry. `file` and
`title` are `TextRuns` over that entry. The other fields are those of `Page`. For the three books of the example it
gives `books/tides.html`, `books/lanterns.html` and `books/maps.html`.

- **In the writer**, after the values are read: one page for each entry, then the steps of every other page.
- **An argument of a new form**, one item of a list, beside `Record` and `Instances`.
- **Refused by name, at the build**: two pages with one file, also between an entry and a written `Page`; a file name
  that no page may have; an empty title; a value that is unknown. `spec check` cannot say it, because it does not
  compute the list.
- **An empty list** gives no page and is no error.
- **A link to such a page** is an `href` with the same runs. The writer checks the form of an address and not that a
  page of that name is there. With this form it has all names, so it can refuse a link to a page that is not there.
- It needs a build of the draft `spec-plugin/4`, as each page of computed values does.

| | Form | Cost |
|---|---|---|
| **A, decided** | `Pages` in the model | One type, one form of an argument, the step in the writer. Nothing in Spec |
| B | Instances from a list, a form of the language | It would serve more than pages. Spec has to give each instance a name and hold rules over it. A page alone does not need it |
| C | As now, by hand | Three declarations for each entry |

## 3. A picture for the light and one for the dark look

**There is not.** `Element` has one `source`, `Overlay` one `logo` and one `icon`. A drawing in `currentColor` takes the
color of the text, which does not help a picture with colors of its own. Tokens can differ for each mode (`light`
and `dark` of an `Overlay`), pictures cannot.

**What fits: one optional second picture, by one rule, at each place that has one.** `sourceDark` of an `Element`,
`logoDark` and `iconDark` of an `Overlay`. In a screen it is `dark="fern::markDark"` beside `source`.

- The first picture is the one for the light look and stays the only one where no second is given. Both have the one
  label.
- **A page of a fixed mode** holds the picture of its mode and not the other.
- **A page of the mode `System`** holds both, and the browser chooses by the query of the tokens
  (`prefers-color-scheme`). A file beside the page stands in a `picture` with a `source`. Of two SVG drawings in the
  page the style sheet hides one. The link of an icon takes `media`; no browser was tried.
- The rules of a picture (D161) hold for the second as for the first. A second without a first is refused by name.
- One function of `images.rs` gives the pair to the Image, the logo and the icon, so it is one rule in the writer.

| | Form | Cost |
|---|---|---|
| **A, decided** | An optional second field at each of the three | Three fields, one rule. No type changes |
| B | A type `Picture` with a light and a dark one, in place of the resource | One form, but `source`, `logo` and `icon` change their type, so every page and overlay changes |
| C | A declaration `DarkPicture` that names a resource and its second | No new field. But a project gets only what its pages refer to, and nothing refers to it: the fault that `Theme.other` repaired |

## 4. A diagram of layers and their links

**There is not.** The one graph is that of a state machine: an edge must have transitions, and the nodes stand row by
row in at most four columns. What can be shown today is a list for each layer, with links.

**What fits: a second diagram beside the state machine, for nodes in layers that the page gives.** A node has a name,
the layer it stands in, a tone and perhaps a link. A link has a start, an end and perhaps a text. The page gives both
lists. The kit knows no repository, no package and no rule on which layer may use which. No repo map goes into the
core kit (the owner).

- **The layout is a function in Spec.** Each layer is a band, the nodes of a band stand in an order that keeps
  crossings few, and a link goes from the edge of one box to the edge of another. A page shows what a unit computes
  (D214), so the positions reach the writer as values. This replaces the layout in `writers/layout` that
  [page-values-design.md](page-values-design.md) section 5 planned: a new program is Spec (adr-0309). The layout of
  the state machine stays where it is (adr-0315).
- **The drawing is new**: boxes in bands and straight links. The one there draws circles and arcs.
- **On a narrow page and for a screen reader** the same lists stand as text: each layer, its nodes, the links of each.
- Known when the page is built, not live. A terminal shows the text and not the drawing.
- *Closing test:* a page with invented names in three layers. Every node stands once in the band of its layer, no two
  boxes meet, every link goes from its start to its end, and the text says the same.

| | Form | Cost |
|---|---|---|
| **A, decided** | A diagram of its own, with its layout in Spec | Two types, one function, one drawing, one part of the kit |
| B | The graph of the state machine takes edges without transitions | The smallest change of the model. Its layout knows no layers, so the picture does not show what is asked |
| C | A picture that the project draws as SVG | Nothing here. The drawing follows no data and no theme |

## 5. The resolver of the terminal

**Not begun, on no branch.** It waits for `declares(T, path)` and for type arguments of the parent of a system
([terminal-design.md](terminal-design.md) §1 and §7).
