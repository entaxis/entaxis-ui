# Decisions on pages, from D244 on

The decisions on the kit, the reader and the page writer. D1 to D243 stand in [console-design.md](console-design.md),
which takes no new one: it has more than half a megabyte, and each check of the history reads each version of it.

**D244 A choice with a first answer (2026-12-25; fixture: `writers/fixtures/jsx/editor/Editor.jsx`; tests:
`writers/ui-web/tests/editor.rs` and `writers/ui-web/tests/browser/editor.spec.mjs`).** *Before.* A Choice had no
answer until the person gave one. A page whose data has a usual answer, such as the role most people take or a verdict
that mostly passes, made the person give it each time.

- **`initial` on a Choice is the value of the option it starts with.** It is the field of D136 with the rule of D136: the
  choice follows the data until the person chooses, then no poll changes it, and its note says when the data changed under
  it. The note is the message `changed`, in the kit `changedMessage` with an English default.
- A value that no option has chooses none. A choice that needs an answer then asks for one before the form is sent.
- When the option the person chose is gone, because the data brings the options, there is no answer of theirs left, and
  the choice follows the data again.
- *Not chosen.* An option marked as the first one: the options often come from the data by a repetition, where the page
  would have to compare each of them, and a second reading of the data would have no rule.

**D245 A button that says it is pressed (2026-12-25; fixture: `writers/fixtures/jsx/editor/Editor.jsx`; tests:
`writers/ui-web/tests/editor.rs` and `writers/ui-web/tests/browser/editor.spec.mjs`).** *Before.* A page could show by
the look of a row alone which of several buttons was the one chosen, and a screen reader heard nothing of it.

- **`Element.pressed`, the attribute `pressed` of the ActionButton, says whether what the button chose holds now.**
  The page writes it as `aria-pressed`, `true` or `false`. It is a Bool known when the page is built or one of the
  data. While the data does not know it, the button is not pressed.
- A pressed button stands on the accent, whatever its emphasis. One that is not pressed looks like a secondary button, or
  stays quiet if it is a quiet one. So a group of them needs no emphasis of its own.
- Without `pressed` a button is what it was: it is announced as neither.
- On another control `pressed` is refused by name.
- *Not chosen.* A Choice drawn as buttons: a choice gives its answer to a form, a button here sends its action at once.
