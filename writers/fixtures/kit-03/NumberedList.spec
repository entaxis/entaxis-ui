spec 0.3

package ui::kit;

use ui;

// An ordered list; each child is one item, numbered in reading order.
Component kitNumberedList {
    symbol: "NumberedList";
    parameters: [kitNumberedList_p_id];
    slots: [kitNumberedList_s_children];
    body: kitNumberedList_n0;
}

Parameter kitNumberedList_p_id {
    name: "id";
    valueType: "Text";
}

SlotDecl kitNumberedList_s_children {
    name: "children";
    content: ui::ResultKind.Block;
}

Body kitNumberedList_n0 {
    form: ui::BodyForm.Element;
    element: kitNumberedList_n0_el;
}

Element kitNumberedList_n0_el {
    id: "n0";
    kind: ui::ElementKind.OrderedList;
    anchor: kitNumberedList_n0_id;
    children: [kitNumberedList_n1];
}

Binding kitNumberedList_n0_id {
    expression: "id";
    dependencies: ["id"];
}

Body kitNumberedList_n1 {
    form: ui::BodyForm.SlotRef;
    slot: kitNumberedList_n1_slot;
}

SlotRef kitNumberedList_n1_slot {
    name: "children";
}
