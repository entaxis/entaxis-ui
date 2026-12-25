spec 0.1

# Semantics and accessibility (entaxis-ui.md §7): role, control, accessible
# name and marks. Source order is the reading order.

package ui

# The role an assistive technology reads. A Meter is a measured value
# within its known range (records/console-design.md D105); Header, Footer,
# Main and Navigation are the landmarks of a page, its banner, its content
# information, its one main content and a set of links (D106). A Brand is
# the brand of a page in its Header, the page's heading of level 1, which a
# branding overlay's brand fills with its name and logo (D118). A Log is a
# polite live region whose new lines are read and old ones are not, the lines
# a run in the page writes (records/run-host-design.md §3.2).
type Role = Link | Button | Heading | Subheading | Paragraph | Code | Group | Collection | Dialog | Choice | Option | Field | Checkbox | Status | Image | Meter | Header | Footer | Main | Navigation | Brand | Log

# The behavior a control has (0.6.x UiControl, and NaturalField,
# DecimalField and DurationField, the fields whose value is a natural
# number, a decimal and a duration; IntegerField, the field of a whole
# number of spec-model/2's Int, records/console-design.md D145;
# OptionalField, a group whose value the person gives or leaves absent,
# D77; ListField, a group of the items the person adds and removes, D78;
# MapField, a group of the entries of distinct keys the person adds and
# removes, D79; Disclosure, a group whose content shows while the person
# opens it by its label, closed at first, D110; Menu, a disclosure of links
# that lies over what stands below it and closes when the person chooses one
# or clicks elsewhere, D183; Summary, the first part of a
# Disclosure without a label, the texts and pictures the person opens it by,
# D186; CodeEditor, a field of many
# lines of code whose value is its text, with the markers of a check drawn
# over it, D129; CodeView, a block of lines of code shown with their
# highlight classes and a check's markers, D135; Filtered, a group of rows
# and the filters that choose which of them show, Filter, a choice of one
# value of a facet of the rows, and FilterCount, the text that says how many
# rows show, D187; CopyButton, a button that puts its value, a text, where
# the person can paste it from, D239). Behavior belongs to the portable tree;
# a theme only changes its presentation.
type Control = Form | TextField | NaturalField | IntegerField | DecimalField | DurationField | Checkbox | SubmitButton | ActionButton | AccessNotice | Tabs | Tab | Dialog | Disclosure | Menu | Summary | Collection | Choice | Option | OptionalField | ListField | MapField | CodeEditor | CodeView | Filtered | Filter | FilterCount | CopyButton

# The semantics of an element: its role, control, accessible name, the
# texts of the buttons of a list or a map that add and remove an entry
# (`addLabel`, `removeLabel`; records/console-design.md D80), the messages
# the runtime shows for the cases the control meets (`messages`, D83),
# whether it is decorative, and the level of a heading. `accessibleName`
# names a Disclosure apart from its label, the summary it shows: a name
# that begins with the label and tells the disclosures of a list apart,
# such as an event's and its instance's (records/console-design.md D152).
# `level` binds a Natural from 1 to 6, known when the page is built (a
# document's title is 1, a section one deeper than the section that holds
# it); without it a heading is level 1 and a subheading level 2 (0.6.x
# roles heading and subheading).
#
# The messages, by control, each code with the placeholders the runtime
# fills (D83): a NaturalField `above` (`label`, `entry`, `limit`) for a
# number above the largest natural; a DecimalField `empty` (`label`),
# `negative`, `malformed` (`label`, `entry`), `fraction` (`label`,
# `entry`, `digits`) and `above` (`label`, `entry`, `limit`); a
# DurationField the same but `fraction`; an IntegerField `empty`
# (`label`), `malformed` (`label`, `entry`), `below` and `above`
# (`label`, `entry`, `limit`), a whole number outside -2^63 to 2^63 - 1
# (D145); a ListField `item` (`label`,
# `position`), the name of an item in a message, and `missing` (`label`),
# an entry without its value; a MapField `key` and `value` (`label`,
# `position`), `missing` and `duplicate` (`label`, `key`, `earlier`,
# `later`), a key two entries hold; an OptionalField `value` (`label`) and
# `missing`; a CodeEditor `heading` (none), the heading of the list of its
# markers, `error`, `warning` and `note` (none), the names of the
# severities, and `marker` (`severity`, `line`, `column`, `message`), a
# marker in the list, its severity named by its message (D129), and
# `changed` (`label`), the note that the data's text changed under the
# person's draft (D136); a CodeView the same but `changed` (D135); a
# TextField and a Choice `changed`, where they take their first text or
# option from the data; a
# FilterCount `shown` (`shown`, `total`), how many of the rows show; a
# CopyButton `copied` (none) and `refused` (`text`), what it says after a
# press, the second with the text it could not copy (D239); a Table
# and a Collection `empty` (none), the line while it has no row or no entry
# (D225); a Form the
# texts of its scope's `error`, as a Query's (ir.spec)
# and `timeout` (none) when no answer arrives within the use's timeout, and the
# texts of its `note`, `unknown` and `repeated` (none; live.spec). The
# label of a control is its accessible name; a part in an entry is named by
# its holder's message.
type Semantics {
    role : Option<Role>
    control : Option<Control>
    label : Option<TextRuns>
    addLabel : Option<TextRuns>
    removeLabel : Option<TextRuns>
    accessibleName : Option<TextRuns>
    messages : List<MessageText> = []
    decorative : Bool = false
    level : Option<Binding>

    # The roles of the controls (controls.spec control_shape).
    check control == Form or control == Tabs or control == Tab or control == OptionalField or control == ListField or control == MapField or control == Disclosure or control == Menu or control == Summary or control == Filtered or control == Filter implies role == Group
    check control == Collection implies role == Collection
    check control == Dialog implies role == Dialog
    check control == Choice implies role == Choice
    check control == Option implies role == Option
    check control == TextField or control == NaturalField or control == IntegerField or control == DecimalField or control == DurationField or control == CodeEditor implies role == Field
    check control == CodeView implies role == Code
    check control == Checkbox implies role == Checkbox
    check control == SubmitButton or control == ActionButton or control == CopyButton implies role == Button
    check control == AccessNotice or control == FilterCount implies role == Status
    # Open: a decorative element has no role and no label, and a text,
    # natural, integer, decimal or duration field, a form, a dialog, a
    # choice, a menu and tabs have a label (§7:
    # every control has a role and a localized name). A disclosure has a
    # label or a Summary (D186), which the writer holds. Needs `present` and
    # `absent` evaluated at check time.
    check decorative implies absent(role) and absent(label)
    check control == TextField or control == NaturalField or control == IntegerField or control == DecimalField or control == DurationField or control == CodeEditor or control == CodeView or control == Form or control == Dialog or control == Choice or control == Tabs or control == Tab or control == Collection or control == OptionalField or control == ListField or control == MapField or control == Menu or control == Filter implies present(label)
    check control == Summary implies absent(label)
    # Open: a list and a map name the texts of their buttons that add and
    # remove an entry, and only they do (records/console-design.md D80).
    # Needs `present` evaluated at check time.
    check control == ListField or control == MapField implies present(addLabel) and present(removeLabel)
    check present(addLabel) or present(removeLabel) implies control == ListField or control == MapField
    # Open: a name apart from the label belongs to a Disclosure (D152).
    # Needs `present` evaluated at check time; the writer holds it.
    check present(accessibleName) implies control == Disclosure
    # The messages of the cases a control meets, each once, and of no other
    # case (records/console-design.md D83).
    check unique(messages)
    check unique(messages.code)
    check control == NaturalField implies contains(messages.code, "above")
    check control == DecimalField implies contains(messages.code, "empty") and contains(messages.code, "negative") and contains(messages.code, "malformed") and contains(messages.code, "fraction") and contains(messages.code, "above")
    check control == DurationField implies contains(messages.code, "empty") and contains(messages.code, "negative") and contains(messages.code, "malformed") and contains(messages.code, "above")
    check control == IntegerField implies contains(messages.code, "empty") and contains(messages.code, "malformed") and contains(messages.code, "below") and contains(messages.code, "above")
    check control == ListField implies contains(messages.code, "item") and contains(messages.code, "missing")
    check control == MapField implies contains(messages.code, "key") and contains(messages.code, "value") and contains(messages.code, "missing") and contains(messages.code, "duplicate")
    check control == OptionalField implies contains(messages.code, "value") and contains(messages.code, "missing")
    check control == CodeEditor implies contains(messages.code, "heading") and contains(messages.code, "error") and contains(messages.code, "warning") and contains(messages.code, "note") and contains(messages.code, "marker") and contains(messages.code, "changed")
    check control == CodeView implies contains(messages.code, "heading") and contains(messages.code, "error") and contains(messages.code, "warning") and contains(messages.code, "note") and contains(messages.code, "marker")
    check control == FilterCount implies contains(messages.code, "shown")
    check control == CopyButton implies contains(messages.code, "copied") and contains(messages.code, "refused")
    check all m in messages : control == TextField or control == Choice or control == NaturalField or control == IntegerField or control == DecimalField or control == DurationField or control == ListField or control == MapField or control == OptionalField or control == CodeEditor or control == CodeView or control == FilterCount or control == CopyButton or control == Collection or control == Form
    check all m in messages : control == FilterCount implies m.code == "shown"
    check all m in messages : control == CopyButton implies m.code == "copied" or m.code == "refused"
    check all m in messages : control == Collection implies m.code == "empty"
    check all m in messages : control == TextField or control == Choice implies m.code == "changed"
    check all m in messages : control == NaturalField implies m.code == "above"
    check all m in messages : control == DecimalField implies m.code == "empty" or m.code == "negative" or m.code == "malformed" or m.code == "fraction" or m.code == "above"
    check all m in messages : control == DurationField implies m.code == "empty" or m.code == "negative" or m.code == "malformed" or m.code == "above"
    check all m in messages : control == IntegerField implies m.code == "empty" or m.code == "malformed" or m.code == "below" or m.code == "above"
    check all m in messages : control == ListField implies m.code == "item" or m.code == "missing"
    check all m in messages : control == MapField implies m.code == "key" or m.code == "value" or m.code == "missing" or m.code == "duplicate"
    check all m in messages : control == OptionalField implies m.code == "value" or m.code == "missing"
    check all m in messages : control == CodeEditor implies m.code == "heading" or m.code == "error" or m.code == "warning" or m.code == "note" or m.code == "marker" or m.code == "changed"
    check all m in messages : control == CodeView implies m.code == "heading" or m.code == "error" or m.code == "warning" or m.code == "note" or m.code == "marker"
    check all m in messages : control == Form implies m.code == "http" or m.code == "httpText" or m.code == "httpEmpty" or m.code == "network" or m.code == "answer" or m.code == "input" or m.code == "timeout" or m.code == "unknown" or m.code == "repeated"
    # Open: a level belongs to a heading. Needs `present` evaluated at check
    # time.
    check present(level) implies role == Heading
    # Open: the level is a constant Natural from 1 to 6. Needs the value of
    # a binding at check time.
    check headingLevel(level)
}
