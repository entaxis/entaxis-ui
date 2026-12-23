# A screen in a terminal

Design for the gap `entaxis-ui-no-terminal-output`: resolved elements become rows of styled cells, and the bytes of
the keyboard become the actions of the screen, with focus, scrolling and resize. Nothing of it is built. Line numbers
refer to this repository at 2cfca1b.

The organization decided the two points of architecture on 2026-12-22: who resolves the elements (adr-0314) and who
computes the layout in cells (adr-0315). The owner decided on 2026-12-23 what a record of a run keeps (adr-0326, §5).
On the same day the organization decided what follows the older outputs beside the web (§1). One point is open: how a
wrong path in a binding fails the check (§1, One resolver in Spec). The build waits for the organization's order.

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
which fires by itself when the frame differs from the one written. No host calls them by name (§5, The seam).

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

### One resolver in Spec (adr-0314)

The resolver of a page is Rust inside the page writer: `writers/ui-web/src/compile.rs` (6,994 lines) mixes scope,
calls, slots, choices and repetitions with the writing of HTML, and `expr.rs` (1,066 lines) evaluates the bindings.
The terminal cannot call it. The resolver is written in Spec over the components as the reader gives them today, and
without a word about cells, so a page can use it too.

- **A binding is read once.** Its text becomes a typed value, an enum with one member for each form `expr.rs` lists. A
  frame evaluates the value and never reads the text.
- **A wrong path fails the check.** A type rule was to go over all bindings of the screen, as the rule of §3 goes over
  its elements. Tried on 2026-12-23 with Spec 6df4da86: such a rule does not see the declared types of a program's
  values. `type_problems(v, T)` is the one function that reads a declared type, and `T` has to be written in the call. A
  type parameter is refused there (`unknown-type`), and a text from a field too (`type-mismatch`). So a rule of this
  package cannot be told the record of an application. The three ways stand below.
- **The page follows.** It resolves with the same functions later, and then `expr.rs` and the resolving half of
  `compile.rs` go. Until then the cases of `expr.rs` run through both, and a difference fails the gate.
- **The time of a frame.** Before anything is built on the resolver, its limit is written here. Then it is measured on
  the benchmark machine with the deepest screen of §6. The measurement waits for the organization's word.
- **Depth.** Spec allows 256 nested calls, so a test holds the deepest screen, sixteen levels of elements.

**Open: how a wrong path fails the check.** The organization decides.

- **A, recommended.** Spec lets `type_problems` take a type parameter, and lets a system give the type arguments of the
  one it extends: `#[extends(Screen<DeskData>)]`, which does not parse today. A function that answers whether a type
  declares a path is better still, because a rule would not read the words of a message. The rule then stands once, in
  `Screen<T>`. Cost: a change of Spec before step 2 of §7.
- **B.** Each application writes the rule at its own screen type, with its record in the call. It works today, and the
  check names the path: `["it.day.nope is not a member of probe::Day"] == []`. Cost: a screen without the rule is not
  checked, and the rule depends on the words of a message.
- **C.** The resolver refuses a wrong path when it runs. Cost: the error comes after the build, against adr-0314.

Not chosen: the reader writing each component as a function of Spec as well (new Rust, two forms of a component), and a
Rust writer for the terminal (handwritten Rust for what Spec can say, against adr-0203 and adr-0309).

### The layout in cells is Spec (adr-0315)

`writers/layout` holds the rules of width: hug, fixed, fill, fractions, tracks, caps, gaps, variants by width. adr-0040
put them in Rust because adr-0039 ruled out functions in Spec. `systems 2` has functions, so that reason is gone. The
page writer uses `diagram` and `graph` of the library and no other module, and these two stay in Rust.

- **The cases first.** The cases of the seven test files become examples in Spec and pass. Then the Rust and its tests
  go in the same landing.
- **Whole cells.** How a remainder is shared is a rule with examples at 80 and at 40 columns. The shares add up to the
  width.
- **One layout for terminals: this one stays.** The catalog has `tui_split` and `system Layout` in its `terminal-ui`
  (read at 591ec76f). They divide one axis by a length, a percentage, a minimum and a fill. Every fill gets the same
  share, because its `value` is not read. There is no gap, cap, hug, wrap or variant by width. Two packages of the
  catalog call `tui_split`: `ui-terminal`, which draws the older `ui-core` as lines, and `ui-kit`. They go together with
  `ui-core` when its users have moved. Nothing is added to them until then, and nothing here calls them.

Not chosen: Spec calling the Rust library. Nothing would go, and Spec calls a library with whole numbers, texts, lists
and records, while this one computes in fractions.

### What follows the older outputs beside the web

UI 0.6.x has three: headless, SwiftUI and Qt. Decided by the organization on 2026-12-23:

- **Headless comes back as the resolver.** A resolved element holds what the headless output observes: role, name,
  content, destination and availability. `spec sim` walks the states of a screen over it. It is a result of its own and
  no part of the terminal, because a terminal refuses elements that it has (§3: Image, Stack, Dialog). No program is
  written for it. This replaces the writer that [headless-writer.md](headless-writer.md) designs.
- **SwiftUI comes back in its phase** (adr-0008), with the controls of the platform.
- **The window output takes over the use of Qt**, once it gives roles and names to the platform's accessibility
  interface and has text input and selection.
- **The terminal takes over none of the three.** No row of the [parity ledger](parity.md) is closed by it. Nothing of
  the three is removed before its rows are proven.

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
  the terminal. So are the characters that change the direction of a line (U+061C, U+200E, U+200F, U+2028 to U+202E,
  U+2066 to U+2069), so no value can show a text in another order than it has. A test holds both.
- **Repaint.** Only rows that changed are written, each at its position.
- **One region scrolls.** Without a Scroll the whole screen does. With one, it takes the rows that the elements above and
  below leave, and those stay in place. While its last row is shown, new rows keep the end in view. After the reader
  scrolled up, the same rows stay in view while the content grows.
- **Too small.** Below 16 columns or 8 rows the screen shows one line that asks for more room.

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
- **`ui-unsupported`, not in the first step:** Stack, a second Scroll, and the controls Dialog, Menu, CodeEditor,
  OptionalField, ListField, MapField, Filtered, Filter and FilterCount.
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
   Enter, Space, Page Up, Page Down, Home and End. While a field has the focus a printable key is text.
3. **Layouts by width.** The model has them (`Variants`, `Frame`, `.model/layout.spec`), and the reader refuses
   `layout`, `width`, `gap` and `padding` (`writers/jsx-syntax/src/slice.rs:878`). A Row and a Grid get the attribute
   `frames`, whose value is a list of `ui::Frame`. The terminal applies it by §1; the page writer's half is
   `entaxis-ui-page-places-no-layout`. The first step works without it, because a row wraps.
4. **Buttons outside a form.** Closed on main: `ActionButton` binds `onPress` anywhere (`kit/ActionButton.jsx`,
   `writers/fixtures/jsx/run/Echo.jsx`). Only the target of the action was missing, which is find 1.

### A conversation

A chat with an agent needs this output. The organization has one that draws by itself: the text, the commands and the
measures of the screen are Spec, and the terminal and the drawing are 2,076 lines of Rust with their tests. It was read
on 2026-12-23 for what this page lacked:

| The chat has | Here |
|---|---|
| The transcript scrolls, the editor and its status stay | One region that scrolls (§2) |
| An answer that grows while the reader reads above it | The same rule |
| A draft of up to 7 rows, a line break with Ctrl-J, a pasted text as one insertion | A TextField with several lines, in the first step. It needs a word in the model: today only CodeEditor has lines |
| Up and Down recall earlier prompts, while the field has the focus | A key the field does not use goes to the program as an action |
| A list of commands above the draft as soon as it begins with `/` | A Repeat of buttons that the program shows. The keys Up, Down and Enter reach it as actions while the field keeps the focus |
| Ctrl-C cancels a turn, else clears the draft, else ends | Ctrl-C is a key (§5) |
| Width at most 108, centred, less space around it below 60 columns | `Frame` and `Variants` of the model, step 5 of §7 |
| Markdown of an answer as styled text | Runs with tones, made by the program |

A **key that the field does not use** is an extension of find 2: `stroke` may name Up, Down, Escape or a key with Ctrl,
and the action is taken while a field has the focus. A printable key stays text there.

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
- **Ctrl-C** is a key: the byte 3 arrives in `data`, and an action may take it (§4, A conversation). A program without
  such an action ends. So that a program that hangs in its own work can be stopped, the host ends it on a Ctrl-C when an
  earlier one has stayed unread for at least one second. The earlier one is then the proof that the program does not
  read. Two quick presses end nothing, so a program that is busy with one step loses no draft. `stop:0` stays the end
  that another process asks for. This changes the earlier text of this page, in which Ctrl-C was the signal. Ctrl-Z does
  nothing.
- **`terminal_write`** takes the whole frame or fails; the host writes the rest of a short write itself.

**What a record of a run keeps (adr-0326, decided by the owner on 2026-12-23).** Bytes of the keyboard can be a
password, and a frame can show one. So the record masks both, `data` of `terminal_try_read` and `data` of
`terminal_write`, unless the binding says `"secret": false`. It is the host's rule for other secrets. A masked record
cannot be replayed; the test of §6 feeds keys through a scenario and needs no record.

Not chosen: masking the keyboard alone, because a record would then show private values of the application, and masking
nothing, because every record of a terminal program would be private material.

### Spec

1. The contract `Terminal` beside the other host contracts (`spec/std/host/`), with a handle type, the five commands
   and the two sources. `docs/host.md` lists `stdin_line` and `stdin_octets` as not specified; this program needs
   neither.
2. The calls in the served module and in the native library, where `V2_Poll` answers their sources.
3. Scripted answers of the contract in the simulator, as the other host contracts have them.
4. A fourth kind of native program. Since 78a1edbf of https://github.com/entaxis/spec, `spec build --entry service
   --target rust/linux-x64` writes one static program for a model that a host polls, with entries for UDP, media and
   protected SIP (its `docs/build.md` §4.9, Native program). The terminal is one more entry of the same form. This is
   the part adr-0237 describes, with the terminal of the host linked in. Both ways are tested, WebAssembly and native.
5. An end that the program chooses. The native program ends today by a signal, or after one when its poll has nothing
   left. A terminal program ends with status 0 without a signal once its terminal is closed and its poll has nothing
   left.

### The seam: the calls, and no name of this repository

The host's entry polls the model (`V2_Poll`) and hands each answer back (`V2_Apply`), as it does for a socket. What it
serves are the operations a model binds with `via boundary::terminal_*`. It knows neither `Screen` nor the name of one
of its operations, so another terminal program needs nothing of this package, and this package can rename its own.

`Console`, a small system in `2-tui/`, holds the terminal and the application's screen as a part. It is written in
step 6 of §7:

| In `Console` | Bound to | Becomes in `Screen` |
|---|---|---|
| `open`, fires by itself at the start | `terminal_open` | `resize` with the first size, before the first frame |
| `read`, a source of the poll | `terminal_try_read` | `receive(data)` |
| `sized`, a source of the poll | `terminal_try_size` | `resize` |
| `write`, fires by itself when the frame differs from the one written | `terminal_write` | (nothing) |
| `leave`, fires by itself when the application has ended | `terminal_close` | (nothing) |
| `stop` | `service_stopping`, which exists | the application's own end |

- **`data` is octets, not a text.** A read can end in the middle of a character or of a key. `Screen` keeps the rest.
- **`idle` is no call of the host.** It is an operation with `#[at(…)]` in `Screen`. The poll gives its instant as
  `due`, as for every deadline, so the entry has no timer for a key of its own.
- **`paint` is no call of the host.** The model fires it, and what reaches the host is the bytes of `terminal_write`.
  The host settles the model after each source it takes, so one read gives at most one frame.
- **The input ended** (`closed`) is answered like a stop: `Console` closes the terminal.

Tried with `spec check` of 78a1edbf, with `udp_bind`, `udp_try_recv` and `udp_send` in the place of the terminal's
calls: a part that receives, a deadline in the part, a write that fires by itself and the stop, 0 errors. It was not
built.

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

1. `rows`, `bytes`, `Screen` with the region that scrolls and the field with several lines, and the closing test over a
   tree written by hand. Both questions that stood here are answered in §1.
2. The resolver over the components of the kit, and the refusals of §3. It waits for the open point of §1. Its limit
   for a frame is written down and measured before step 3.
3. `stroke` in the model, the reader and the page writer.
4. The rules of width in Spec, then the Rust modules of §1 go.
5. `frames` in the reader.
6. `Console`, the binding to the host, when §5 is there.
