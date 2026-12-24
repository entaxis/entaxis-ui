spec 0.3

package ui::kit;

use ui;

// A table of rows and columns; its first child may be its TableCaption, then TableRow elements of TableHeader and TableCell components. The caption names it, or label where it has none; its rows scroll in it, by the arrow keys too. Leading rows of header cells head the columns; a header cell in another row heads its row. While it has no other row it shows emptyMessage in their place.
Component kitDataTable {
    symbol: "DataTable";
    parameters: [kitDataTable_p_id, kitDataTable_p_label, kitDataTable_p_emptyMessage];
    slots: [kitDataTable_s_children];
    body: kitDataTable_n0;
}

Parameter kitDataTable_p_id {
    name: "id";
    valueType: "Text";
}

Parameter kitDataTable_p_label {
    name: "label";
    valueType: "Option<Text>";
}

Parameter kitDataTable_p_emptyMessage {
    name: "emptyMessage";
    valueType: "Text";
    default: "No entries";
}

SlotDecl kitDataTable_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitDataTable_n0 {
    form: ui::BodyForm.Element;
    element: kitDataTable_n0_el;
}

Element kitDataTable_n0_el {
    id: "n0";
    kind: ui::ElementKind.Table;
    anchor: kitDataTable_n0_id;
    semantics: kitDataTable_n0_sem;
    children: [kitDataTable_n1];
}

Binding kitDataTable_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Semantics kitDataTable_n0_sem {
    label: kitDataTable_n0_label;
    messages: [kitDataTable_n0_emptyMessage];
}

MessageText kitDataTable_n0_emptyMessage {
    code: "empty";
    text: kitDataTable_n0_emptyMessage_text;
}

TextRuns kitDataTable_n0_emptyMessage_text {
    runs: [kitDataTable_n0_emptyMessage_text_r0];
}

Run kitDataTable_n0_emptyMessage_text_r0 {
    form: ui::RunForm.Binding;
    binding: kitDataTable_n0_emptyMessage_text_r0_v;
}

Binding kitDataTable_n0_emptyMessage_text_r0_v {
    expression: "emptyMessage";
    dependencies: ["emptyMessage"];
}

TextRuns kitDataTable_n0_label {
    runs: [kitDataTable_n0_label_r0];
}

Run kitDataTable_n0_label_r0 {
    form: ui::RunForm.Binding;
    binding: kitDataTable_n0_label_r0_v;
}

Binding kitDataTable_n0_label_r0_v {
    expression: "label";
    dependencies: ["label"];
}

Body kitDataTable_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitDataTable_n1_slot;
}

SlotRef kitDataTable_n1_slot {
    name: "children";
}
