spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A field of many lines of code, whose draft is its text under its form key, with the markers of a check drawn over that text - each a place from a line and column to an end line and column, columns counted in characters, with its severity and message, as studio answers spec's diagnostics - in its gutter beside the line numbers and in the list of their messages below it, each of which moves the caret to its range. The markers come from the data and change without touching the draft, the caret or the scroll position; markers is absent for none, and file names the file shown, whose markers alone are drawn. Given lines of runs with spec's highlight classes, the text is highlighted where a line is as the data has it. Given initial, the draft starts from that text of the data and follows it until the person edits it; then a poll never overwrites it, and changedMessage notes that the data changed under it. With tabIndents true the Tab key inserts indentation and Escape, then Tab, moves on; with false Tab moves the focus. Put the instructions in the body, and how to leave the field where Tab indents; the messages name the list's heading, each severity, and a marker in the list by its severity, line, column and message.
kitCodeEditor : Component {
    symbol = "CodeEditor"
    parameters = [kitCodeEditor_p_id, kitCodeEditor_p_name, kitCodeEditor_p_label, kitCodeEditor_p_markers, kitCodeEditor_p_lines, kitCodeEditor_p_file, kitCodeEditor_p_initial, kitCodeEditor_p_tabIndents, kitCodeEditor_p_headingMessage, kitCodeEditor_p_errorMessage, kitCodeEditor_p_warningMessage, kitCodeEditor_p_noteMessage, kitCodeEditor_p_markerMessage, kitCodeEditor_p_changedMessage]
    slots = [kitCodeEditor_s_children]
    body = kitCodeEditor_n0
}

kitCodeEditor_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitCodeEditor_p_name : Parameter {
    name = "name"
    valueType = "Text"
}

kitCodeEditor_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitCodeEditor_p_markers : Parameter {
    name = "markers"
    valueType = "Option<List<ui::Marker>>"
}

kitCodeEditor_p_lines : Parameter {
    name = "lines"
    valueType = "Option<List<ui::CodeLine>>"
}

kitCodeEditor_p_file : Parameter {
    name = "file"
    valueType = "Option<Text>"
}

kitCodeEditor_p_initial : Parameter {
    name = "initial"
    valueType = "Option<Text>"
}

kitCodeEditor_p_tabIndents : Parameter {
    name = "tabIndents"
    valueType = "Bool"
}

kitCodeEditor_p_headingMessage : Parameter {
    name = "headingMessage"
    valueType = "Text"
    default = "Problems"
}

kitCodeEditor_p_errorMessage : Parameter {
    name = "errorMessage"
    valueType = "Text"
    default = "Error"
}

kitCodeEditor_p_warningMessage : Parameter {
    name = "warningMessage"
    valueType = "Text"
    default = "Warning"
}

kitCodeEditor_p_noteMessage : Parameter {
    name = "noteMessage"
    valueType = "Text"
    default = "Note"
}

kitCodeEditor_p_markerMessage : Parameter {
    name = "markerMessage"
    valueType = "Text"
    default = "{severity} at line {line}, column {column}: {message}"
}

kitCodeEditor_p_changedMessage : Parameter {
    name = "changedMessage"
    valueType = "Text"
    default = "{label}: the text changed on the server since you began editing; your draft is kept"
}

kitCodeEditor_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitCodeEditor_n0 : Body {
    form = Element
    element = kitCodeEditor_n0_el
}

kitCodeEditor_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitCodeEditor_n0_id
    text = kitCodeEditor_n0_runs
    field = kitCodeEditor_n0_name
    markers = kitCodeEditor_n0_markers
    tabIndents = kitCodeEditor_n0_tabIndents
    lines = kitCodeEditor_n0_lines
    file = kitCodeEditor_n0_file
    initial = kitCodeEditor_n0_initial
    appearance = kitCodeEditor_n0_app
    semantics = kitCodeEditor_n0_sem
}

kitCodeEditor_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitCodeEditor_n0_runs : TextRuns {
    runs = [kitCodeEditor_n0_r0]
}

kitCodeEditor_n0_r0 : Run {
    form = SlotRef
    slot = kitCodeEditor_n0_r0_slot
}

kitCodeEditor_n0_r0_slot : SlotRef {
    name = "children"
}

kitCodeEditor_n0_name : TextRuns {
    runs = [kitCodeEditor_n0_name_r0]
}

kitCodeEditor_n0_name_r0 : Run {
    form = Binding
    binding = kitCodeEditor_n0_name_r0_v
}

kitCodeEditor_n0_name_r0_v : Binding {
    expression = "name"
    dependencies = ["name"]
}

kitCodeEditor_n0_markers : Binding {
    expression = "markers"
    dependencies = ["markers"]
}

kitCodeEditor_n0_tabIndents : Binding {
    expression = "tabIndents"
    dependencies = ["tabIndents"]
}

kitCodeEditor_n0_lines : Binding {
    expression = "lines"
    dependencies = ["lines"]
}

kitCodeEditor_n0_file : Binding {
    expression = "file"
    dependencies = ["file"]
}

kitCodeEditor_n0_initial : Binding {
    expression = "initial"
    dependencies = ["initial"]
}

kitCodeEditor_n0_app : Appearance {
    variant = kitCodeEditor_n0_variant
}

kitCodeEditor_n0_variant : TextRuns {
    runs = [kitCodeEditor_n0_variant_r0]
}

kitCodeEditor_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-editor"
}

kitCodeEditor_n0_sem : Semantics {
    role = Field
    control = CodeEditor
    label = kitCodeEditor_n0_label
    messages = [kitCodeEditor_n0_headingMessage, kitCodeEditor_n0_errorMessage, kitCodeEditor_n0_warningMessage, kitCodeEditor_n0_noteMessage, kitCodeEditor_n0_markerMessage, kitCodeEditor_n0_changedMessage]
}

kitCodeEditor_n0_headingMessage : MessageText {
    code = "heading"
    text = kitCodeEditor_n0_headingMessage_text
}

kitCodeEditor_n0_headingMessage_text : TextRuns {
    runs = [kitCodeEditor_n0_headingMessage_text_r0]
}

kitCodeEditor_n0_headingMessage_text_r0 : Run {
    form = Binding
    binding = kitCodeEditor_n0_headingMessage_text_r0_v
}

kitCodeEditor_n0_headingMessage_text_r0_v : Binding {
    expression = "headingMessage"
    dependencies = ["headingMessage"]
}

kitCodeEditor_n0_errorMessage : MessageText {
    code = "error"
    text = kitCodeEditor_n0_errorMessage_text
}

kitCodeEditor_n0_errorMessage_text : TextRuns {
    runs = [kitCodeEditor_n0_errorMessage_text_r0]
}

kitCodeEditor_n0_errorMessage_text_r0 : Run {
    form = Binding
    binding = kitCodeEditor_n0_errorMessage_text_r0_v
}

kitCodeEditor_n0_errorMessage_text_r0_v : Binding {
    expression = "errorMessage"
    dependencies = ["errorMessage"]
}

kitCodeEditor_n0_warningMessage : MessageText {
    code = "warning"
    text = kitCodeEditor_n0_warningMessage_text
}

kitCodeEditor_n0_warningMessage_text : TextRuns {
    runs = [kitCodeEditor_n0_warningMessage_text_r0]
}

kitCodeEditor_n0_warningMessage_text_r0 : Run {
    form = Binding
    binding = kitCodeEditor_n0_warningMessage_text_r0_v
}

kitCodeEditor_n0_warningMessage_text_r0_v : Binding {
    expression = "warningMessage"
    dependencies = ["warningMessage"]
}

kitCodeEditor_n0_noteMessage : MessageText {
    code = "note"
    text = kitCodeEditor_n0_noteMessage_text
}

kitCodeEditor_n0_noteMessage_text : TextRuns {
    runs = [kitCodeEditor_n0_noteMessage_text_r0]
}

kitCodeEditor_n0_noteMessage_text_r0 : Run {
    form = Binding
    binding = kitCodeEditor_n0_noteMessage_text_r0_v
}

kitCodeEditor_n0_noteMessage_text_r0_v : Binding {
    expression = "noteMessage"
    dependencies = ["noteMessage"]
}

kitCodeEditor_n0_markerMessage : MessageText {
    code = "marker"
    text = kitCodeEditor_n0_markerMessage_text
}

kitCodeEditor_n0_markerMessage_text : TextRuns {
    runs = [kitCodeEditor_n0_markerMessage_text_r0]
}

kitCodeEditor_n0_markerMessage_text_r0 : Run {
    form = Binding
    binding = kitCodeEditor_n0_markerMessage_text_r0_v
}

kitCodeEditor_n0_markerMessage_text_r0_v : Binding {
    expression = "markerMessage"
    dependencies = ["markerMessage"]
}

kitCodeEditor_n0_changedMessage : MessageText {
    code = "changed"
    text = kitCodeEditor_n0_changedMessage_text
}

kitCodeEditor_n0_changedMessage_text : TextRuns {
    runs = [kitCodeEditor_n0_changedMessage_text_r0]
}

kitCodeEditor_n0_changedMessage_text_r0 : Run {
    form = Binding
    binding = kitCodeEditor_n0_changedMessage_text_r0_v
}

kitCodeEditor_n0_changedMessage_text_r0_v : Binding {
    expression = "changedMessage"
    dependencies = ["changedMessage"]
}

kitCodeEditor_n0_label : TextRuns {
    runs = [kitCodeEditor_n0_label_r0]
}

kitCodeEditor_n0_label_r0 : Run {
    form = Binding
    binding = kitCodeEditor_n0_label_r0_v
}

kitCodeEditor_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}
