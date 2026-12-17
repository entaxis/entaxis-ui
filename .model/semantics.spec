spec 0.1

# Semantics and accessibility (entaxis-ui.md §7): role, control, accessible
# name and marks. Source order is the reading order.

package ui

# The role an assistive technology reads.
type Role = Link | Button | Heading | Subheading | Paragraph | Code | Group | Collection | Dialog | Choice | Option | Field | Checkbox | Status | Image

# The behavior a control has (0.6.x UiControl, and NaturalField,
# DecimalField and DurationField, the fields whose value is a natural
# number, a decimal and a duration; OptionalField, a group whose value the
# person gives or leaves absent, records/console-design.md D77; ListField, a
# group of the items the person adds and removes, D78; MapField, a group of
# the entries of distinct keys the person adds and removes, D79). Behavior
# belongs to the portable tree; a theme only changes its presentation.
type Control = Form | TextField | NaturalField | DecimalField | DurationField | Checkbox | SubmitButton | ActionButton | AccessNotice | Tabs | Tab | Dialog | Collection | Choice | Option | OptionalField | ListField | MapField

# The semantics of an element: its role, control, accessible name, the
# texts of the buttons of a list or a map that add and remove an entry
# (`addLabel`, `removeLabel`; records/console-design.md D80), whether
# it is decorative, and the level of a heading. `level` binds a Natural from
# 1 to 6, known when the page is built (a document's title is 1, a section
# one deeper than the section that holds it); without it a heading is level
# 1 and a subheading level 2 (0.6.x roles heading and subheading).
type Semantics {
    role : Option<Role>
    control : Option<Control>
    label : Option<TextRuns>
    addLabel : Option<TextRuns>
    removeLabel : Option<TextRuns>
    decorative : Bool = false
    level : Option<Binding>

    # The roles of the controls (controls.spec control_shape).
    check control == Form or control == Tabs or control == Tab or control == OptionalField or control == ListField or control == MapField implies role == Group
    check control == Collection implies role == Collection
    check control == Dialog implies role == Dialog
    check control == Choice implies role == Choice
    check control == Option implies role == Option
    check control == TextField or control == NaturalField or control == DecimalField or control == DurationField implies role == Field
    check control == Checkbox implies role == Checkbox
    check control == SubmitButton or control == ActionButton implies role == Button
    check control == AccessNotice implies role == Status
    # Open: a decorative element has no role and no label, and a text,
    # natural, decimal or duration field, a form, a dialog, a choice and
    # tabs have a label (§7:
    # every control has a role and a localized name). Needs `present` and
    # `absent` evaluated at check time.
    check decorative implies absent(role) and absent(label)
    check control == TextField or control == NaturalField or control == DecimalField or control == DurationField or control == Form or control == Dialog or control == Choice or control == Tabs or control == Tab or control == Collection or control == OptionalField or control == ListField or control == MapField implies present(label)
    # Open: a list and a map name the texts of their buttons that add and
    # remove an entry, and only they do (records/console-design.md D80).
    # Needs `present` evaluated at check time.
    check control == ListField or control == MapField implies present(addLabel) and present(removeLabel)
    check present(addLabel) or present(removeLabel) implies control == ListField or control == MapField
    # Open: a level belongs to a heading. Needs `present` evaluated at check
    # time.
    check present(level) implies role == Heading
    # Open: the level is a constant Natural from 1 to 6. Needs the value of
    # a binding at check time.
    check headingLevel(level)
}
