# A screen in a terminal

Design for the gap `entaxis-ui-no-terminal-output`: resolved elements become rows of styled cells, and the bytes of
the keyboard become the actions of the screen, with focus, scrolling and resize. Nothing of it is built. Line numbers
refer to this repository at 2cfca1b.

Points marked **open** are architecture or security. Each lists its options, and the organization decides it before
the build starts.

## 1. Form

The terminal is a package of functions and one system in Entaxis Spec, `2-tui/` (the place `systems-ui.spec` and
`ui-proof.spec` name for it). The simulator runs it and `spec build` compiles it for Rust, from one source. Its files
open with `systems 2`: `spec 0.3` refuses a function with a body (`profile-function-body`), and a unit may mix files
of both lines, so the model and the kit stay as they are.

| Part | Takes | Gives |
|---|---|---|
| resolve | the components of a screen, the program's values, the screen's own state | a tree of resolved elements |
| rows | the tree, the width | lines of styled spans, and the place of each control |
| bytes | the lines, the height, the first line shown | the bytes the terminal is sent |
| `system Screen` | size, bytes of the keyboard, a deadline | an event for each action, and the bytes to write |

`Screen` keeps the width and the height, the first line shown, the focused control by its instance path, the drafts of
the fields, the open disclosures and selected tabs, the bytes of a key that is not complete, and the last frame. Its
operations are `resize`, `receive(data)`, `idle` (a lone Escape has no second byte, so a deadline ends it) and `paint`,
which fires by itself when the frame differs from the one written.

An application extends the system and links the event to its own part:

```
#[extends(Screen)]
system Desk {
    part day: Day {};
    let arguments: Map<String, Any> = {day: {note: parts.day.note}};
    deliver { Acted: [day.act]; }
}
```

### What was tried

Four small units outside the repository, with the installed `spec`:

- A screen with text, a table, wide characters, wrapping, buttons, focus, scrolling and two sizes. The simulator, the
  interpreter and the built Rust give the same trace, the bytes of each frame included (§6).
- Components given as data, as the reader writes them today, and a recursive function that resolves them. The
  simulator and the interpreter agree.
- A type rule that names an element a terminal cannot show. `spec check` stops with the element's name (§3).
- The application above. Its answer to an action repaints the screen in the same step.

### Open: who resolves the elements

The resolver of a page is Rust inside the page writer: `writers/ui-web/src/compile.rs` (6,994 lines) mixes scope,
calls, slots, choices and repetitions with the writing of HTML, and `expr.rs` (1,066 lines) evaluates the bindings.
The terminal cannot call it.

- **A. The reader writes each component as a function of Spec as well.** Spec types the values and the bindings, and
  the build compiles them. A binding's text is already Spec's own expression, so it is copied. Costs: new Rust in
  `ui-reader` for eight body forms, and two forms of each component that have to agree.
- **B. A resolver in Spec over the components as they are read today (recommended).** No new Rust, one form of a
  component, and nothing for Spec to build first. Costs: a small evaluator of the binding texts in Spec, beside
  `expr.rs` until the page writer uses it; a wrong path is found by a scenario or at the run, not by the type check;
  the bindings are evaluated for each frame. The time of a frame is not measured. Spec allows 256 nested calls, so a
  test has to hold the deepest screen, sixteen levels of elements.
- **C. A Rust writer for the terminal** that takes the resolver out of `compile.rs`. It adds handwritten Rust for
  what Spec can say, against adr-0203 and adr-0309.

B is written without a word about cells, so a page can use the same resolver later. If the measured time of a frame
is too long, A replaces it and the parts after the resolver stay.

### Open: who computes the layout in cells

`writers/layout` holds the rules of width: hug, fixed, fill, fractions, tracks, caps, gaps, variants by width. adr-0040
put them in Rust because adr-0039 ruled out functions in Spec. `systems 2` has functions, so that reason is gone. The
page writer uses `diagram` and `graph` of the library and no other module.

- **A. The rules move to Spec (recommended).** The functions of `layout`, `placement`, `fitting` and `page` are written
  again in `systems 2` with the cases of their tests as examples, and the Rust goes. It needs an amendment of adr-0040;
  `diagram` and `graph` stay under it.
- **B. Spec calls the Rust library.** Nothing is written twice, and nothing goes. Spec calls a library with whole
  numbers, texts, lists and records (its docs/build.md, section 8.0), and this one computes in fractions, so Spec has to
  build that first.

### What goes

- **With the layout in Spec:** `layout`, `placement`, `fitting`, `page`, `engine`, `num`, `text` and `case` of
  `writers/layout/src`, 2,967 lines, and the seven test files that call only them, 1,478 lines, and part of
  `direct_calls.rs`. The rows of the parity ledger they prove move to the examples in Spec first.
- **When a page is resolved in Spec too:** the resolving half of `compile.rs` and `expr.rs`.
- **In a program that uses it:** its handwritten terminal loop, once §5 is there.

Handwritten Rust that stays or comes: the reader takes two new attributes and the page writer writes one (§4), because
both are Rust today. The calls of §5 are Rust in the host. Nothing else is planned outside `.spec`.

## 2. What is shared with the page

| Shared | The terminal's own |
|---|---|
| `jsx-syntax` and `ui-reader`: JSX to components | rows, wrapping, the width of a character |
| the model `.model/`: components, elements, roles, controls, actions, messages | the order of focus and the keys |
| the kit's components, as written | how a control looks in cells |
| the tones of a theme | which of the 16 colours, bold, dim or reverse a tone is |
| the resolver, when the page uses it | scrolling, repaint, resize |

No writer holds the structure of a screen (adr-0036): the terminal knows kinds, roles and controls, and never the name
of a component of the kit.

- **Lines.** A column stacks its children, a row puts them beside each other and wraps when they do not fit. A cell is
  8 logical units wide, so 80 columns are 640 units and 40 columns are 320, and a variant by width means the same in a
  terminal and in a page.
- **Controls.** Button `[ Save  s ]`, checkbox `[x]`, field `Name: text`, secret field `*`, disclosure `>` and `v`,
  badge `[late]`, a bar and a meter in block characters with their text.
- **No meaning by colour alone.** Focus is reverse video. A tone always has its text or mark beside its colour. The
  colours are the terminal's own 16, so the reader's theme holds.
- **Width of a character.** One cell, two for the wide East Asian ranges and emoji, none for a combining mark, from a
  table in Spec. A family of joined emoji may be measured too wide.
- **Text from data is only text.** Control characters in a value are shown as U+FFFD, so no value can send a command to
  the terminal. A test holds it with an escape sequence in a value.
- **Repaint.** Only rows that changed are written, each at its position.

## 3. What a terminal cannot show

A rule of the screen's type names each such element at check time, before a build:

```
error[check-failed]: `probe::desk` breaks the type rule `probe::unshown(self.root) == []` of
`probe::TerminalScreen` (held at check time): `["Ring share"] == []`
```

The rule gives the element, its id, its component and the class of the refusal. The classes are those of the
[headless writer](headless-writer.md).

- **`ui-inexpressible`, no form in cells:** Image (a decorative one too: it is not left out silently), Ring, RingPart,
  Graph, Host.
- **`ui-unsupported`, not in the first step:** Stack, a Scroll inside the page, and the controls Dialog, Menu,
  CodeEditor, OptionalField, ListField, MapField, Filtered, Filter and FilterCount.
- **`ui-out-of-scope`, belongs to a page:** a Query, a Program, an action with an HTTP request, a link to a route or
  a document.

The other 24 kinds and 18 controls are shown. A link to another site is its text and its address. An element inside a
branch that is not taken is refused as well, because the rule reads the component and not one state of it.

## 4. The four finds

1. **An action without a service.** An `ui::Action` with neither `transport` nor `run` is the program's own: the screen
   emits its name with its arguments, and the application takes the event. The model allows it today. The page writer
   keeps refusing it by name (`writers/ui-web/src/compile.rs:2913`), because a page has no program to give it to.
2. **A key for an action.** `Action` gets the field `stroke`, one key. Every button of the action shows it, in a page as
   `aria-keyshortcuts` too. Two actions of one screen with the same key fail the check, as do the reserved keys: Tab,
   Enter, Space, Escape, the arrows, Page Up, Page Down, Home, End and Ctrl-C. While a field has the focus a printable
   key is text.
3. **Layouts by width.** The model has them (`Variants`, `Frame`, `.model/layout.spec`), and the reader refuses
   `layout`, `width`, `gap` and `padding` (`writers/jsx-syntax/src/slice.rs:878`). A Row and a Grid get the attribute
   `frames`, whose value is a list of `ui::Frame`. The terminal applies it by §1; the page writer's half is
   `entaxis-ui-page-places-no-layout`. The first step works without it, because a row wraps.
4. **Buttons outside a form.** Closed on main: `ActionButton` binds `onPress` anywhere (`kit/ActionButton.jsx`,
   `writers/fixtures/jsx/run/Echo.jsx`). Only the target of the action was missing, which is find 1.

## 5. What it needs from the host and from Spec

### The host: five calls and two sources

The rows follow the pattern of `tcp_try_recv`: a call answers at once, and `wait` is the one place that blocks. `stdin`
reads its input to the end and cannot be used. The capability is `Terminal` (`terminal`), in the module's calls and in
the native library.

| Call | Takes | Gives | Refuses |
|---|---|---|---|
| `terminal_open` | (none) | `terminal` int, `width` int, `height` int, `failure` string | `not-allowed` |
| `terminal_try_read` | `terminal` int, `size` int | `data` bytes, `closed` bool, `failure` string, `pending` bool | `not-open` |
| `terminal_try_size` | `terminal` int | `width` int, `height` int, `failure` string, `pending` bool | `not-open` |
| `terminal_write` | `terminal` int, `data` bytes | `failure` string | `not-open` |
| `terminal_close` | `terminal` int | `ok` bool | `not-open` |

- **Sources of `wait`:** `terminal:<id>`, ready when bytes are there or the input ended, and `resize:<id>`, ready when
  the size changed since the last `terminal_try_size`. The deadline and `stop:0` exist.
- **`terminal_open`** sets raw input, the second screen, a hidden cursor and marked paste. Input or output that is no
  terminal answers the failure `not-a-terminal`, and nothing is written. One terminal is open at a time.
- **The host puts the terminal back** at every end of the run: `terminal_close`, the exit, a refusal, a trap, a panic
  and a signal. A program that failed cannot do it itself.
- **Ctrl-C** stays a signal and arrives as `stop:0`, so a program that hangs in its own work can be stopped. Ctrl-Z
  does nothing.
- **`terminal_write`** takes the whole frame or fails; the host writes the rest of a short write itself.

**Open, security: what a record of a run keeps.** Bytes of the keyboard can be a password, and a frame can show one.

- **A. Both are masked unless the binding says `"secret": false` (recommended).** It is the host's rule for other
  secrets. Cost: a masked record cannot be replayed; the test of §6 feeds keys through a scenario and needs no record.
- **B. Only the keyboard is masked.** A record then shows what was on the screen, private values of the application
  included.
- **C. Nothing is masked.** Every record of a terminal program is private material.

### Spec

1. The contract `Terminal` beside the other host contracts (`spec/std/host/`), with a handle type, the five commands
   and the two sources. `docs/host.md` lists `stdin_line` and `stdin_octets` as not specified; this program needs
   neither.
2. The calls in the served module and in the native library, where `V2_Poll` answers their sources.
3. Scripted answers of the contract in the simulator, as the other host contracts have them.
4. A program for Rust that serves such a system. Today `spec build --entry service --target rust` refuses: "a service of
   a model that reads the clock or fires by itself takes its clock from the runner (docs/run.md §1.5), on Cir/WasiWasm32
   only: on Rust/LinuxX64 no runner serves it". This is the part adr-0237 describes, with the terminal of the host
   linked in. Both ways are tested, WebAssembly and native.
5. A finding from the trial: a declared function with the name of a built-in, `wrap`, is accepted and never called. The
   built-in runs in its place, and the check does not say so.

Everything before the real terminal needs none of these: §1 to §4 and the closing test run on what Spec has today.

## 6. Closing test

One screen of the kit with a text, a table, a field, a checkbox, two buttons and a disclosure, in more lines than 24.
One scenario opens it at 80x24, feeds a list of keys byte by byte (Tab, text, Enter, an action's key, arrows, Page Down,
a lone Escape, a sequence cut in two), changes the size to 40x12 and feeds the rest.

- `spec conformance --executor sim --executor rust` compares the traces: every frame as bytes, every action with its
  arguments, the focus after each key. Equal traces are the proof, and no program has to be written to drive it.
- One case for each refusal of §3 holds the name in its message.
- A value with an escape sequence, a wide character at the edge of a row, and a screen of sixteen levels are cases of
  their own.
- The gate runs both commands as steps of `task check`.

The trial of §1 has this form already. Its 11 trace lines are the same in the simulator, in the interpreter and in
built Rust, each without and with optimization.

When the calls of §5 exist, one more test runs the built program in a pseudo-terminal of the host's own tests and
compares its bytes with the scenario's.

## 7. Order of the build

1. `rows`, `bytes`, `Screen` and the closing test over a tree written by hand.
2. The resolver over the components of the kit, and the refusals of §3.
3. `stroke` in the model, the reader and the page writer.
4. The rules of width in Spec, then the Rust modules of §1 go.
5. `frames` in the reader.
6. The binding to the host, when §5 is there.
