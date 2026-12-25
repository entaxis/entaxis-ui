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

**D246 A form that sends itself as the person changes it (2026-12-25; fixture: `writers/fixtures/jsx/editor/Editor.jsx`;
tests: `writers/ui-web/tests/editor.rs` and `writers/ui-web/tests/browser/editor.spec.mjs`).** *Before.* The IR had the
event Change, and the page writer refused it. A search or a preview needed a button that the person pressed after each
word, or a script of the page beside the kit.

- **A form binds Change in place of Submit**: `onChange` with the scope `as`, on the form or on the call of the kit's
  `Form`. It sends its action with the draft whenever the person changes an entry, adds or removes one, or says that an
  optional value is given. What a reading brings into an entry sends nothing.
- **One request at a time, and the last change is always sent.** A change while a request is pending waits for its
  answer and is sent once after it, with the entries of then. So a slow service gets few requests, a fast one an answer
  for each letter, and the answer shown last is the one to the entries that stand there. The page needs no waiting time
  of its own.
- Enter, and a SubmitButton where the form has one, send at once, as in a form that binds Submit.
- **An entry that does not hold is not sent.** Once the person has finished it, the entry shows its message, and one
  without a message of its own is marked as invalid. Its form is sent again as soon as every entry holds.
- When the page does not know whether a request took effect (D208), a change waits until the reads after it are there.
- *Not chosen.* Change on a single field: the scope with its phase, its answer and its error is the form's, and a field
  has no place for them. Change on another control stays refused by name.
- *Not chosen.* Submit and Change on one form: a scope has one action, so a form binds one of them.

**D247 A choice as a list that opens (2026-12-25; fixture: `writers/fixtures/jsx/editor/Editor.jsx`; tests:
`writers/ui-web/tests/editor.rs` and `writers/ui-web/tests/browser/editor.spec.mjs`).** *Before.* A Choice showed every
option, each on a line of its own. Beside a search, twenty of them took more room than what was found.

- **`rows={1}` on a Choice shows the option it has chosen and opens the list of them.** It is the field `rows` of
  D240: how many lines the control has. Without it a choice shows every option, as before.
- The page writes the browser's own list, a `select` under its label, so the keyboard, the screen reader and a telephone
  have what they know. Its first entry is a dash that stands for no answer and is not offered in the list.
- Everything else is the choice of before: the closed set (D150), whether it needs an answer, the first option from the
  data with its note (D244), and the draft, which holds the member it has chosen.
- **An option of such a list is plain text.** A mark, a code or a link in it is refused by name, because the browser
  draws the entries.
- Another number of lines is refused by name. A terminal shows every option of such a choice.
- *Not chosen.* A field of its own for it: how many lines a control has is what `rows` says already.
