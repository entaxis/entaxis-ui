spec 0.3

package ui::kit;

use ui;

// The title of a DataTable, which names it.
Component kitTableCaption {
    symbol: "TableCaption";
    parameters: [kitTableCaption_p_id];
    slots: [kitTableCaption_s_children];
    body: kitTableCaption_n0;
}

Parameter kitTableCaption_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitTableCaption_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitTableCaption_n0 {
    form: ui::BodyForm.Element;
    element: kitTableCaption_n0_el;
}

Element kitTableCaption_n0_el {
    id: "n0";
    kind: ui::ElementKind.Caption;
    anchor: kitTableCaption_n0_id;
    text: kitTableCaption_n0_runs;
}

Binding kitTableCaption_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitTableCaption_n0_runs {
    runs: [kitTableCaption_n0_r0];
}

Run kitTableCaption_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitTableCaption_n0_r0_slot;
}

SlotRef kitTableCaption_n0_r0_slot {
    name: "children";
}
