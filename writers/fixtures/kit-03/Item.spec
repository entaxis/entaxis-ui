spec 0.3

package ui::kit;

use ui;

// One item of a BulletList or a NumberedList.
Component kitItem {
    symbol: "Item";
    parameters: [kitItem_p_id];
    slots: [kitItem_s_children];
    body: kitItem_n0;
}

Parameter kitItem_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitItem_s_children {
    name: "children";
    content: ui::ResultKind.Inline;
}

Body kitItem_n0 {
    form: ui::BodyForm.Element;
    element: kitItem_n0_el;
}

Element kitItem_n0_el {
    id: "n0";
    kind: ui::ElementKind.ListItem;
    anchor: kitItem_n0_id;
    text: kitItem_n0_runs;
}

Binding kitItem_n0_id {
    expression: "id";
    dependencies: ["id"];
}

TextRuns kitItem_n0_runs {
    runs: [kitItem_n0_r0];
}

Run kitItem_n0_r0 {
    form: ui::RunForm.SlotRef;
    slot: kitItem_n0_r0_slot;
}

SlotRef kitItem_n0_r0_slot {
    name: "children";
}
