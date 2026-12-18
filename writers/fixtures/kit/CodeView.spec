spec 0.1

package ui::kit

use ui::{Appearance, Binding, Body, Component, Element, MessageText, Parameter, Run, Semantics, SlotDecl, SlotRef, TextRuns}

# A block of lines of code from the data, read only - each line its runs, each run its text and spec's highlight class, colored by the theme's token of that class, a class without one shown as plain code - with the gutter of the line numbers and the markers of a check drawn over the lines, each a place from a line and column to an end line and column, columns counted in characters, with its severity and message, as studio answers spec's diagnostics, and listed below with their messages, each of which scrolls to its range. markers is absent for none; file names the file shown, whose markers alone are drawn. Put a caption in the body; the messages name the list's heading, each severity, and a marker in the list by its severity, line, column and message.
kitCodeView : Component {
    symbol = "CodeView"
    parameters = [kitCodeView_p_id, kitCodeView_p_label, kitCodeView_p_lines, kitCodeView_p_markers, kitCodeView_p_file, kitCodeView_p_headingMessage, kitCodeView_p_errorMessage, kitCodeView_p_warningMessage, kitCodeView_p_noteMessage, kitCodeView_p_markerMessage]
    slots = [kitCodeView_s_children]
    body = kitCodeView_n0
}

kitCodeView_p_id : Parameter {
    name = "id"
    valueType = "Text"
}

kitCodeView_p_label : Parameter {
    name = "label"
    valueType = "Text"
}

kitCodeView_p_lines : Parameter {
    name = "lines"
    valueType = "List<ui::CodeLine>"
}

kitCodeView_p_markers : Parameter {
    name = "markers"
    valueType = "Option<List<ui::Marker>>"
}

kitCodeView_p_file : Parameter {
    name = "file"
    valueType = "Option<Text>"
}

kitCodeView_p_headingMessage : Parameter {
    name = "headingMessage"
    valueType = "Text"
    default = "Problems"
}

kitCodeView_p_errorMessage : Parameter {
    name = "errorMessage"
    valueType = "Text"
    default = "Error"
}

kitCodeView_p_warningMessage : Parameter {
    name = "warningMessage"
    valueType = "Text"
    default = "Warning"
}

kitCodeView_p_noteMessage : Parameter {
    name = "noteMessage"
    valueType = "Text"
    default = "Note"
}

kitCodeView_p_markerMessage : Parameter {
    name = "markerMessage"
    valueType = "Text"
    default = "{severity} at line {line}, column {column}: {message}"
}

kitCodeView_s_children : SlotDecl {
    name = "children"
    content = Inline
}

kitCodeView_n0 : Body {
    form = Element
    element = kitCodeView_n0_el
}

kitCodeView_n0_el : Element {
    id = "n0"
    kind = Text
    anchor = kitCodeView_n0_id
    text = kitCodeView_n0_runs
    markers = kitCodeView_n0_markers
    lines = kitCodeView_n0_lines
    file = kitCodeView_n0_file
    appearance = kitCodeView_n0_app
    semantics = kitCodeView_n0_sem
}

kitCodeView_n0_id : Binding {
    expression = "id"
    dependencies = ["id"]
}

kitCodeView_n0_runs : TextRuns {
    runs = [kitCodeView_n0_r0]
}

kitCodeView_n0_r0 : Run {
    form = SlotRef
    slot = kitCodeView_n0_r0_slot
}

kitCodeView_n0_r0_slot : SlotRef {
    name = "children"
}

kitCodeView_n0_markers : Binding {
    expression = "markers"
    dependencies = ["markers"]
}

kitCodeView_n0_lines : Binding {
    expression = "lines"
    dependencies = ["lines"]
}

kitCodeView_n0_file : Binding {
    expression = "file"
    dependencies = ["file"]
}

kitCodeView_n0_app : Appearance {
    variant = kitCodeView_n0_variant
}

kitCodeView_n0_variant : TextRuns {
    runs = [kitCodeView_n0_variant_r0]
}

kitCodeView_n0_variant_r0 : Run {
    form = Literal
    literal = "kit-code-view"
}

kitCodeView_n0_sem : Semantics {
    role = Code
    control = CodeView
    label = kitCodeView_n0_label
    messages = [kitCodeView_n0_headingMessage, kitCodeView_n0_errorMessage, kitCodeView_n0_warningMessage, kitCodeView_n0_noteMessage, kitCodeView_n0_markerMessage]
}

kitCodeView_n0_headingMessage : MessageText {
    code = "heading"
    text = kitCodeView_n0_headingMessage_text
}

kitCodeView_n0_headingMessage_text : TextRuns {
    runs = [kitCodeView_n0_headingMessage_text_r0]
}

kitCodeView_n0_headingMessage_text_r0 : Run {
    form = Binding
    binding = kitCodeView_n0_headingMessage_text_r0_v
}

kitCodeView_n0_headingMessage_text_r0_v : Binding {
    expression = "headingMessage"
    dependencies = ["headingMessage"]
}

kitCodeView_n0_errorMessage : MessageText {
    code = "error"
    text = kitCodeView_n0_errorMessage_text
}

kitCodeView_n0_errorMessage_text : TextRuns {
    runs = [kitCodeView_n0_errorMessage_text_r0]
}

kitCodeView_n0_errorMessage_text_r0 : Run {
    form = Binding
    binding = kitCodeView_n0_errorMessage_text_r0_v
}

kitCodeView_n0_errorMessage_text_r0_v : Binding {
    expression = "errorMessage"
    dependencies = ["errorMessage"]
}

kitCodeView_n0_warningMessage : MessageText {
    code = "warning"
    text = kitCodeView_n0_warningMessage_text
}

kitCodeView_n0_warningMessage_text : TextRuns {
    runs = [kitCodeView_n0_warningMessage_text_r0]
}

kitCodeView_n0_warningMessage_text_r0 : Run {
    form = Binding
    binding = kitCodeView_n0_warningMessage_text_r0_v
}

kitCodeView_n0_warningMessage_text_r0_v : Binding {
    expression = "warningMessage"
    dependencies = ["warningMessage"]
}

kitCodeView_n0_noteMessage : MessageText {
    code = "note"
    text = kitCodeView_n0_noteMessage_text
}

kitCodeView_n0_noteMessage_text : TextRuns {
    runs = [kitCodeView_n0_noteMessage_text_r0]
}

kitCodeView_n0_noteMessage_text_r0 : Run {
    form = Binding
    binding = kitCodeView_n0_noteMessage_text_r0_v
}

kitCodeView_n0_noteMessage_text_r0_v : Binding {
    expression = "noteMessage"
    dependencies = ["noteMessage"]
}

kitCodeView_n0_markerMessage : MessageText {
    code = "marker"
    text = kitCodeView_n0_markerMessage_text
}

kitCodeView_n0_markerMessage_text : TextRuns {
    runs = [kitCodeView_n0_markerMessage_text_r0]
}

kitCodeView_n0_markerMessage_text_r0 : Run {
    form = Binding
    binding = kitCodeView_n0_markerMessage_text_r0_v
}

kitCodeView_n0_markerMessage_text_r0_v : Binding {
    expression = "markerMessage"
    dependencies = ["markerMessage"]
}

kitCodeView_n0_label : TextRuns {
    runs = [kitCodeView_n0_label_r0]
}

kitCodeView_n0_label_r0 : Run {
    form = Binding
    binding = kitCodeView_n0_label_r0_v
}

kitCodeView_n0_label_r0_v : Binding {
    expression = "label"
    dependencies = ["label"]
}
