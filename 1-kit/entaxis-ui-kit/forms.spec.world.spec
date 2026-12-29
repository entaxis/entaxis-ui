// entaxis-ui-kit/forms.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.


/// A named form groups the controls in reading order. Its host supplies the submit handler.
component Form(id: String, label: String, children: html) {
    <Column id={id} role="group" control="Form" variant="kit-form" label={label}>{children}</Column>
}

/// A required, single-line field. Put the instructions in the body.
component TextField(id: String, label: String, children: html) {
    <Text id={id} role="field" control="TextField" variant="kit-field" label={label}>{children}</Text>
}

/// An optional choice, initially unchecked. The body supplies its visible name.
component Checkbox(id: String, children: html) {
    <Text id={id} role="checkbox" control="Checkbox" variant="kit-checkbox">{children}</Text>
}

/// Request submission of the containing form.
component SubmitButton(id: String, children: html) {
    <Text id={id} role="button" control="SubmitButton" variant="kit-submit">{children}</Text>
}

/// A secondary action such as reloading a snapshot.
component ActionButton(id: String, children: html) {
    <Text id={id} role="button" control="ActionButton" variant="kit-action">{children}</Text>
}

/// Announce the public status of an action or an access decision.
component AccessNotice(id: String, children: html) {
    <Text id={id} role="status" control="AccessNotice" variant="kit-notice">{children}</Text>
}

/// A modal region. Its opener and form are bound by stable IDs.
component Dialog(id: String, label: String, children: html) {
    <Column id={id} role="dialog" control="Dialog" variant="kit-dialog" label={label}>{children}</Column>
}

/// The selected value is the stable ID of one option.
component Choice(id: String, label: String, children: html) {
    <Column id={id} role="choice" control="Choice" variant="kit-choice" label={label}>{children}</Column>
}

/// Visible text can change independently of the stored identity.
component Option(id: String, children: html) {
    <Text id={id} role="option" control="Option">{children}</Text>
}
