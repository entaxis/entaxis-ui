spec 0.3

package ui::kit;

use ui;

// A field of many lines of code, whose draft is its text under its form key, with the markers of a check drawn over that text - each a place from a line and column to an end line and column, columns counted in characters, with its severity and message, as studio answers spec's diagnostics - in its gutter beside the line numbers and in the list of their messages below it, each of which moves the caret to its range. The markers come from the data and change without touching the draft, the caret or the scroll position; markers is absent for none, and file names the file shown, whose markers alone are drawn. Given lines of runs with spec's highlight classes, the text is highlighted where a line is as the data has it. Given initial, the draft starts from that text of the data and follows it until the person edits it; then a poll never overwrites it, and changedMessage notes that the data changed under it. With tabIndents true the Tab key inserts indentation and Escape, then Tab, moves on; with false Tab moves the focus. Put the instructions in the body, and how to leave the field where Tab indents; the messages name the list's heading, each severity, and a marker in the list by its severity, line, column and message.
Component kitCodeEditor {
    symbol: "CodeEditor";
    parameters: [kitCodeEditor_p_id, kitCodeEditor_p_name, kitCodeEditor_p_label, kitCodeEditor_p_markers, kitCodeEditor_p_lines, kitCodeEditor_p_file, kitCodeEditor_p_initial, kitCodeEditor_p_tabIndents, kitCodeEditor_p_headingMessage, kitCodeEditor_p_errorMessage, kitCodeEditor_p_warningMessage, kitCodeEditor_p_noteMessage, kitCodeEditor_p_markerMessage, kitCodeEditor_p_changedMessage];
    slots: [kitCodeEditor_s_children];
    body: kitCodeEditor_n0;
}

Parameter kitCodeEditor_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitCodeEditor_p_name {
    name: "name";
    valueType: "Text";
}

Parameter kitCodeEditor_p_label {
    name: "label";
    valueType: "Text";
}

Parameter kitCodeEditor_p_markers {
    name: "markers";
    valueType: "Option<List<ui::Marker>>";
}

Parameter kitCodeEditor_p_lines {
    name: "lines";
    valueType: "Option<List<ui::CodeLine>>";
}

Parameter kitCodeEditor_p_file {
    name: "file";
    valueType: "Option<Text>";
}

Parameter kitCodeEditor_p_initial {
    name: "initial";
    valueType: "Option<Text>";
}

Parameter kitCodeEditor_p_tabIndents {
    name: "tabIndents";
    valueType: "Bool";
}

Parameter kitCodeEditor_p_headingMessage {
    name: "headingMessage";
    valueType: "Text";
    default: "Problems";
}

Parameter kitCodeEditor_p_errorMessage {
    name: "errorMessage";
    valueType: "Text";
    default: "Error";
}

Parameter kitCodeEditor_p_warningMessage {
    name: "warningMessage";
    valueType: "Text";
    default: "Warning";
}

Parameter kitCodeEditor_p_noteMessage {
    name: "noteMessage";
    valueType: "Text";
    default: "Note";
}

Parameter kitCodeEditor_p_markerMessage {
    name: "markerMessage";
    valueType: "Text";
    default: "{severity} at line {line}, column {column}: {message}";
}

Parameter kitCodeEditor_p_changedMessage {
    name: "changedMessage";
    valueType: "Text";
    default: "{label}: the text changed on the server since you began editing; your draft is kept";
}

SlotDecl kitCodeEditor_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitCodeEditor_n0 {
    form: ui::BodyForm.Element;
    element: kitCodeEditor_n0_el;
}

Element kitCodeEditor_n0_el {
    id: "n0";
    kind: ui::ElementKind.Text;
    anchor: kitCodeEditor_n0_id;
    text: kitCodeEditor_n0_runs;
    field: kitCodeEditor_n0_name;
    markers: kitCodeEditor_n0_markers;
    tabIndents: kitCodeEditor_n0_tabIndents;
    lines: kitCodeEditor_n0_lines;
    file: kitCodeEditor_n0_file;
    initial: kitCodeEditor_n0_initial;
    appearance: kitCodeEditor_n0_app;
    semantics: kitCodeEditor_n0_sem;
}

Binding kitCodeEditor_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitCodeEditor_n0_runs {
    runs: [kitCodeEditor_n0_r0];
}

Run kitCodeEditor_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitCodeEditor_n0_r0_slot;
}

SlotRef kitCodeEditor_n0_r0_slot {
    name: "children";
}

TextRuns kitCodeEditor_n0_name {
    runs: [kitCodeEditor_n0_name_r0];
}

Run kitCodeEditor_n0_name_r0 {
    form: ui::RunForm.Binding;
    binding: kitCodeEditor_n0_name_r0_v;
}

Binding kitCodeEditor_n0_name_r0_v {
    expression: "name";
    dependencies: ["name"];
}

Binding kitCodeEditor_n0_markers {
    expression: "markers";
    dependencies: ["markers"];
}

Binding kitCodeEditor_n0_tabIndents {
    expression: "tabIndents";
    dependencies: ["tabIndents"];
}

Binding kitCodeEditor_n0_lines {
    expression: "lines";
    dependencies: ["lines"];
}

Binding kitCodeEditor_n0_file {
    expression: "file";
    dependencies: ["file"];
}

Binding kitCodeEditor_n0_initial {
    expression: "initial";
    dependencies: ["initial"];
}

Appearance kitCodeEditor_n0_app {
    variant: kitCodeEditor_n0_variant;
}

TextRuns kitCodeEditor_n0_variant {
    runs: [kitCodeEditor_n0_variant_r0];
}

Run kitCodeEditor_n0_variant_r0 {
    form: ui::RunForm.Literal;
    literal: "kit-editor";
}

Semantics kitCodeEditor_n0_sem {
    role: ui::Role.Field;
    control: ui::Control.CodeEditor;
    label: kitCodeEditor_n0_label;
    messages: [kitCodeEditor_n0_headingMessage, kitCodeEditor_n0_errorMessage, kitCodeEditor_n0_warningMessage, kitCodeEditor_n0_noteMessage, kitCodeEditor_n0_markerMessage, kitCodeEditor_n0_changedMessage];
}

MessageText kitCodeEditor_n0_headingMessage {
    code: "heading";
    text: kitCodeEditor_n0_headingMessage_text;
}

TextRuns kitCodeEditor_n0_headingMessage_text {
    runs: [kitCodeEditor_n0_headingMessage_text_r0];
}

Run kitCodeEditor_n0_headingMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitCodeEditor_n0_headingMessage_text_r0_v;
}

Binding kitCodeEditor_n0_headingMessage_text_r0_v {
    expression: "headingMessage";
    dependencies: ["headingMessage"];
}

MessageText kitCodeEditor_n0_errorMessage {
    code: "error";
    text: kitCodeEditor_n0_errorMessage_text;
}

TextRuns kitCodeEditor_n0_errorMessage_text {
    runs: [kitCodeEditor_n0_errorMessage_text_r0];
}

Run kitCodeEditor_n0_errorMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitCodeEditor_n0_errorMessage_text_r0_v;
}

Binding kitCodeEditor_n0_errorMessage_text_r0_v {
    expression: "errorMessage";
    dependencies: ["errorMessage"];
}

MessageText kitCodeEditor_n0_warningMessage {
    code: "warning";
    text: kitCodeEditor_n0_warningMessage_text;
}

TextRuns kitCodeEditor_n0_warningMessage_text {
    runs: [kitCodeEditor_n0_warningMessage_text_r0];
}

Run kitCodeEditor_n0_warningMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitCodeEditor_n0_warningMessage_text_r0_v;
}

Binding kitCodeEditor_n0_warningMessage_text_r0_v {
    expression: "warningMessage";
    dependencies: ["warningMessage"];
}

MessageText kitCodeEditor_n0_noteMessage {
    code: "note";
    text: kitCodeEditor_n0_noteMessage_text;
}

TextRuns kitCodeEditor_n0_noteMessage_text {
    runs: [kitCodeEditor_n0_noteMessage_text_r0];
}

Run kitCodeEditor_n0_noteMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitCodeEditor_n0_noteMessage_text_r0_v;
}

Binding kitCodeEditor_n0_noteMessage_text_r0_v {
    expression: "noteMessage";
    dependencies: ["noteMessage"];
}

MessageText kitCodeEditor_n0_markerMessage {
    code: "marker";
    text: kitCodeEditor_n0_markerMessage_text;
}

TextRuns kitCodeEditor_n0_markerMessage_text {
    runs: [kitCodeEditor_n0_markerMessage_text_r0];
}

Run kitCodeEditor_n0_markerMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitCodeEditor_n0_markerMessage_text_r0_v;
}

Binding kitCodeEditor_n0_markerMessage_text_r0_v {
    expression: "markerMessage";
    dependencies: ["markerMessage"];
}

MessageText kitCodeEditor_n0_changedMessage {
    code: "changed";
    text: kitCodeEditor_n0_changedMessage_text;
}

TextRuns kitCodeEditor_n0_changedMessage_text {
    runs: [kitCodeEditor_n0_changedMessage_text_r0];
}

Run kitCodeEditor_n0_changedMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitCodeEditor_n0_changedMessage_text_r0_v;
}

Binding kitCodeEditor_n0_changedMessage_text_r0_v {
    expression: "changedMessage";
    dependencies: ["changedMessage"];
}

TextRuns kitCodeEditor_n0_label {
    runs: [kitCodeEditor_n0_label_r0];
}

Run kitCodeEditor_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitCodeEditor_n0_label_r0_v;
}

Binding kitCodeEditor_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}
