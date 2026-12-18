spec 0.1

# The markers of a code editor (records/console-design.md D105, D106): each
# a range of the editor's text with the severity and the message of a
# check's finding. A CodeEditor (semantics.spec) binds a live list of them
# (Element.markers, ir.spec) and draws each over its text, in its gutter and
# in the list of their messages below it, without touching the draft.

package ui

# A place in a text: its line and its column, each counted from 1, the
# column in Unicode code points from the start of the line, as spec counts
# the place of a diagnostic (`file:line:col`, records/console-design.md
# D106): a character outside the Basic Multilingual Plane, such as an emoji,
# is one column, a tab one column.
type TextPosition {
    line : Natural
    column : Natural

    check line >= 1
    check column >= 1
}

# How grave a marker is: the severities of spec's diagnostics, the gravest
# first.
type MarkerSeverity = Error | Warning | Note

# A marker: the range of the text from `from` up to `to`, `to` excluded as
# the end of spec's spans is, its severity and its message. An empty range
# marks the character at `from`; a place past the end of its line or of the
# text marks the end of that line or of the text (D106).
type Marker {
    from : TextPosition
    to : TextPosition
    severity : MarkerSeverity
    message : Text

    check from.line < to.line or (from.line == to.line and from.column <= to.column)
}
