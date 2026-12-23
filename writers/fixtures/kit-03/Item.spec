spec 0.3

package ui::kit;

use ui;

// One item of a BulletList or a NumberedList; it holds text, or kit elements such as a heading, a link or a list of its own.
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
    content: ui::ResultKind.Block;
}

Body kitItem_n0 {
    form: ui::BodyForm.Element;
    element: kitItem_n0_el;
}

Element kitItem_n0_el {
    id: "n0";
    kind: ui::ElementKind.ListItem;
    anchor: kitItem_n0_id;
    children: [kitItem_n1];
}

Binding kitItem_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Body kitItem_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitItem_n1_slot;
}

SlotRef kitItem_n1_slot {
    name: "children";
}
