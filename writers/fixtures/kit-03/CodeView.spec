spec 0.3

package ui::kit;

use ui;

// A block of lines of code from the data, read only - each line its runs, each run its text and spec's highlight class, colored by the theme's token of that class, a class without one shown as plain code - with the gutter of the line numbers and the markers of a check drawn over the lines, each a place from a line and column to an end line and column, columns counted in characters, with its severity and message, as studio answers spec's diagnostics, and listed below with their messages, each of which scrolls to its range. markers is absent for none; file names the file shown, whose markers alone are drawn. Put a caption in the body; the messages name the list's heading, each severity, and a marker in the list by its severity, line, column and message.
Component kitCodeView {
    symbol: "CodeView";
    parameters: [kitCodeView_p_id, kitCodeView_p_label, kitCodeView_p_lines, kitCodeView_p_markers, kitCodeView_p_file, kitCodeView_p_headingMessage, kitCodeView_p_errorMessage, kitCodeView_p_warningMessage, kitCodeView_p_noteMessage, kitCodeView_p_markerMessage];
    slots: [kitCodeView_s_children];
    body: kitCodeView_n0;
}

Parameter kitCodeView_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitCodeView_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitCodeView_p_lines {
    name: "lines";
    valueType: "List<ui::CodeLine>";
}

Parameter kitCodeView_p_markers {
    name: "markers";
    valueType: "Option<List<ui::Marker>>";
}

Parameter kitCodeView_p_file {
    name: "file";
    valueType: "Option<Text>";
}

Parameter kitCodeView_p_headingMessage {
    name: "headingMessage";
    valueType: "Text";
    default: "Problems";
}

Parameter kitCodeView_p_errorMessage {
    name: "errorMessage";
    valueType: "Text";
    default: "Error";
}

Parameter kitCodeView_p_warningMessage {
    name: "warningMessage";
    valueType: "Text";
    default: "Warning";
}

Parameter kitCodeView_p_noteMessage {
    name: "noteMessage";
    valueType: "Text";
    default: "Note";
}

Parameter kitCodeView_p_markerMessage {
    name: "markerMessage";
    valueType: "Text";
    default: "{severity} at line {line}, column {column}: {message}";
}

SlotDecl kitCodeView_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitCodeView_n0 {
    form: ui::BodyForm.Element;
    element: kitCodeView_n0_el;
}

Element kitCodeView_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitCodeView_n0_id;
    text: kitCodeView_n0_runs;
    markers: kitCodeView_n0_markers;
    lines: kitCodeView_n0_lines;
    file: kitCodeView_n0_file;
    appearance: kitCodeView_n0_app;
    semantics: kitCodeView_n0_sem;
}

Binding kitCodeView_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitCodeView_n0_runs {
    runs: [kitCodeView_n0_r0];
}

Run kitCodeView_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitCodeView_n0_r0_slot;
}

SlotRef kitCodeView_n0_r0_slot {
    name: "children";
}

Binding kitCodeView_n0_markers {
    expression: "markers";
    dependencies: ["markers"];
}

Binding kitCodeView_n0_lines {
    expression: "lines";
    dependencies: ["lines"];
}

Binding kitCodeView_n0_file {
    expression: "file";
    dependencies: ["file"];
}

Appearance kitCodeView_n0_app {
    variant: kitCodeView_n0_variant;
}

TextRuns kitCodeView_n0_variant {
    runs: [kitCodeView_n0_variant_r0];
}

Run kitCodeView_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-code-view";
}

Semantics kitCodeView_n0_sem {
    role: ui::Role.Code;
    control: ui::Control.CodeView;
    label: kitCodeView_n0_label;
    messages: [kitCodeView_n0_headingMessage, kitCodeView_n0_errorMessage, kitCodeView_n0_warningMessage, kitCodeView_n0_noteMessage, kitCodeView_n0_markerMessage];
}

MessageText kitCodeView_n0_headingMessage {
    code: "heading";
    text: kitCodeView_n0_headingMessage_text;
}

TextRuns kitCodeView_n0_headingMessage_text {
    runs: [kitCodeView_n0_headingMessage_text_r0];
}

Run kitCodeView_n0_headingMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitCodeView_n0_headingMessage_text_r0_v;
}

Binding kitCodeView_n0_headingMessage_text_r0_v {
    expression: "headingMessage";
    dependencies: ["headingMessage"];
}

MessageText kitCodeView_n0_errorMessage {
    code: "error";
    text: kitCodeView_n0_errorMessage_text;
}

TextRuns kitCodeView_n0_errorMessage_text {
    runs: [kitCodeView_n0_errorMessage_text_r0];
}

Run kitCodeView_n0_errorMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitCodeView_n0_errorMessage_text_r0_v;
}

Binding kitCodeView_n0_errorMessage_text_r0_v {
    expression: "errorMessage";
    dependencies: ["errorMessage"];
}

MessageText kitCodeView_n0_warningMessage {
    code: "warning";
    text: kitCodeView_n0_warningMessage_text;
}

TextRuns kitCodeView_n0_warningMessage_text {
    runs: [kitCodeView_n0_warningMessage_text_r0];
}

Run kitCodeView_n0_warningMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitCodeView_n0_warningMessage_text_r0_v;
}

Binding kitCodeView_n0_warningMessage_text_r0_v {
    expression: "warningMessage";
    dependencies: ["warningMessage"];
}

MessageText kitCodeView_n0_noteMessage {
    code: "note";
    text: kitCodeView_n0_noteMessage_text;
}

TextRuns kitCodeView_n0_noteMessage_text {
    runs: [kitCodeView_n0_noteMessage_text_r0];
}

Run kitCodeView_n0_noteMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitCodeView_n0_noteMessage_text_r0_v;
}

Binding kitCodeView_n0_noteMessage_text_r0_v {
    expression: "noteMessage";
    dependencies: ["noteMessage"];
}

MessageText kitCodeView_n0_markerMessage {
    code: "marker";
    text: kitCodeView_n0_markerMessage_text;
}

TextRuns kitCodeView_n0_markerMessage_text {
    runs: [kitCodeView_n0_markerMessage_text_r0];
}

Run kitCodeView_n0_markerMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitCodeView_n0_markerMessage_text_r0_v;
}

Binding kitCodeView_n0_markerMessage_text_r0_v {
    expression: "markerMessage";
    dependencies: ["markerMessage"];
}

TextRuns kitCodeView_n0_label {
    runs: [kitCodeView_n0_label_r0];
}

Run kitCodeView_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitCodeView_n0_label_r0_v;
}

Binding kitCodeView_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}
