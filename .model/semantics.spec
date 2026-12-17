spec 0.1

# Semantics and accessibility (entaxis-ui.md §7): role, control, accessible
# name and marks. Source order is the reading order.

package ui

# The role an assistive technology reads.
type Role = Link | Button | Heading | Subheading | Paragraph | Code | Group | Collection | Dialog | Choice | Option | Field | Checkbox | Status | Image

# The behavior a control has (0.6.x UiControl, and NaturalField, a field
# whose value is a natural number). Behavior belongs to the portable tree; a
# theme only changes its presentation.
type Control = Form | TextField | NaturalField | Checkbox | SubmitButton | ActionButton | AccessNotice | Tabs | Tab | Dialog | Collection | Choice | Option

# The semantics of an element: its role, control, accessible name and
# whether it is decorative.
type Semantics {
    role : Option<Role>
    control : Option<Control>
    label : Option<TextRuns>
    decorative : Bool = false

    # The roles of the controls (controls.spec control_shape).
    check control == Form or control == Tabs or control == Tab implies role == Group
    check control == Collection implies role == Collection
    check control == Dialog implies role == Dialog
    check control == Choice implies role == Choice
    check control == Option implies role == Option
    check control == TextField or control == NaturalField implies role == Field
    check control == Checkbox implies role == Checkbox
    check control == SubmitButton or control == ActionButton implies role == Button
    check control == AccessNotice implies role == Status
    # Open: a decorative element has no role and no label, and a text or
    # natural field, a form, a dialog, a choice and tabs have a label (§7:
    # every control has a role and a localized name). Needs `present` and
    # `absent` evaluated at check time.
    check decorative implies absent(role) and absent(label)
    check control == TextField or control == NaturalField or control == Form or control == Dialog or control == Choice or control == Tabs or control == Tab or control == Collection implies present(label)
}
