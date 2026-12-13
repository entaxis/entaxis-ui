part entaxis-ui-kit;

/// A named form groups the controls in reading order. Its host supplies the submit handler.
component Form(id: String, label: String, children: html) {
    <Column id={id} role="group" variant="kit-form" label={label}>{children}</Column>
}

/// A required, single-line field. Put the instructions in the body.
component TextField(id: String, label: String, children: html) {
    <Text id={id} role="field" variant="kit-field" label={label}>{children}</Text>
}

/// An optional choice, initially unchecked. The body supplies its visible name.
component Checkbox(id: String, children: html) {
    <Text id={id} role="checkbox" variant="kit-checkbox">{children}</Text>
}

/// Request submission of the containing form.
component SubmitButton(id: String, children: html) {
    <Text id={id} role="button" variant="kit-submit">{children}</Text>
}

/// A secondary action such as reloading a snapshot.
component ActionButton(id: String, children: html) {
    <Text id={id} role="button" variant="kit-action">{children}</Text>
}

/// Announce the public status of an action or an access decision.
component AccessNotice(id: String, children: html) {
    <Text id={id} role="status" variant="kit-notice">{children}</Text>
}
